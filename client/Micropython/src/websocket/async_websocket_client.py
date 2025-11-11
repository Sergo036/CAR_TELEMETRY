import uasyncio as asyncio
import usocket as socket
import ustruct as struct
import ubinascii
import urandom as random
import json
import time
from micropython import const

# WebSocket opcodes
WS_OPCODE_CONTINUATION = const(0x0)
WS_OPCODE_TEXT = const(0x1)
WS_OPCODE_BINARY = const(0x2)
WS_OPCODE_CLOSE = const(0x8)
WS_OPCODE_PING = const(0x9)
WS_OPCODE_PONG = const(0xA)

class WebSocketException(Exception):
    pass

class WebSocketConnectionClosed(WebSocketException):
    pass

class AsyncWebSocketClient:
    def __init__(self, max_message_size=4096, receive_timeout=30):
        self.socket = None
        self.connected = False
        self.max_message_size = max_message_size
        self.receive_timeout = receive_timeout
        
        # Callbacks
        self.on_message = None
        self.on_error = None
        self.on_close = None
        self.on_connect = None
        
    async def connect(self, url, headers=None, timeout=10):
        try:
            # Парсинг URL
            if url.startswith('ws://'):
                secure = False
                host_port = url[5:].split('/', 1)
            elif url.startswith('wss://'):
                secure = True
                host_port = url[6:].split('/', 1)
            else:
                raise WebSocketException("Invalid URL scheme")
            
            host = host_port[0]
            path = '/' + host_port[1] if len(host_port) > 1 else '/'
            
            if ':' in host:
                host, port_str = host.split(':', 1)
                port = int(port_str)
            else:
                port = 443 if secure else 80
            
            # print(f"🔗 Connecting to {host}:{port}{path}")
            
            # Создаем блокирующий сокет для подключения
            addr_info = socket.getaddrinfo(host, port)[0][-1]
            self.socket = socket.socket()
            self.socket.connect(addr_info)
            # print("✅ Socket connected")
            
            # SSL если нужно
            if secure:
                try:
                    import ussl
                    self.socket = ussl.wrap_socket(self.socket, server_hostname=host)
                    # print("🔒 SSL secured")
                except ImportError:
                    raise WebSocketException("SSL not supported")
            
            self.socket.setblocking(False)
            
            await self._handshake(host, path, headers)
            self.connected = True
            
            if self.on_connect:
                self.on_connect()
                
            # print(f"✅ WebSocket connected to {url}")
            return True
            
        except Exception as e:
            self.connected = False
            if self.socket:
                self.socket.close()
                self.socket = None
            raise WebSocketException(f"Connection failed: {e}")
    
    async def _handshake(self, host, path, headers):
        key = self._generate_key()
        handshake_headers = [
            f"GET {path} HTTP/1.1",
            f"Host: {host}",
            "Upgrade: websocket",
            "Connection: Upgrade",
            f"Sec-WebSocket-Key: {key}",
            "Sec-WebSocket-Version: 13",
            "User-Agent: MicroPython-WebSocket-Client/1.0"
        ]
        
        if headers:
            for key, value in headers.items():
                handshake_headers.append(f"{key}: {value}")
        
        handshake = "\r\n".join(handshake_headers) + "\r\n\r\n"
        
        # Отправляем handshake
        await self._send_all(handshake.encode())
        
        # Получаем и проверяем ответ
        response = await self._receive_handshake_response()
        
        if "101 Switching Protocols" not in response:
            raise WebSocketException("Handshake failed")
        
        # print("✅ WebSocket handshake successful")
    
    def _generate_key(self):
        """Генерация ключа для WebSocket"""
        key = bytearray(16)
        for i in range(16):
            key[i] = random.getrandbits(8)
        return ubinascii.b2a_base64(key).decode().strip()
    
    async def _receive_handshake_response(self):
        """Получение ответа handshake"""
        response = b""
        start_time = time.ticks_ms()
        
        while b"\r\n\r\n" not in response:
            try:
                chunk = self.socket.recv(256)
                if chunk:
                    response += chunk
                else:
                    await asyncio.sleep(0.01)
            except OSError as e:
                if e.errno == 11:  # EAGAIN
                    await asyncio.sleep(0.01)
                else:
                    raise
            
            # Таймаут
            if time.ticks_diff(time.ticks_ms(), start_time) > 5000:  # 5 секунд
                raise WebSocketException("Handshake timeout")
        
        return response.decode()
    
    async def _send_all(self, data):
        """Отправка всех данных с обработкой EAGAIN"""
        total_sent = 0
        while total_sent < len(data):
            try:
                sent = self.socket.send(data[total_sent:])
                if sent is None:
                    await asyncio.sleep(0.01)
                    continue
                total_sent += sent
            except OSError as e:
                if e.errno == 11:  # EAGAIN
                    await asyncio.sleep(0.01)
                else:
                    raise
    
    async def send(self, message, opcode=WS_OPCODE_TEXT):
        """Отправка сообщения"""
        if not self.connected:
            raise WebSocketConnectionClosed("WebSocket is not connected")
        
        try:
            # Подготовка данных
            if isinstance(message, dict):
                data = json.dumps(message).encode()
            elif isinstance(message, str):
                data = message.encode()
            elif isinstance(message, bytes):
                data = message
            else:
                data = str(message).encode()
            
            # Создание и отправка фрейма
            frame = self._create_frame(data, opcode)
            await self._send_all(frame)
            # print(f"📤 Sent: {message}")
            
        except Exception as e:
            self.connected = False
            if self.on_error:
                self.on_error(e)
            raise WebSocketException(f"Send failed: {e}")
    
    def _create_frame(self, payload, opcode):
        """Создание WebSocket фрейма"""
        frame = bytearray()
        
        # FIN bit + opcode
        frame.append(0x80 | opcode)
        
        # Mask bit + payload length
        payload_len = len(payload)
        if payload_len < 126:
            frame.append(0x80 | payload_len)
        elif payload_len < 65536:
            frame.append(0x80 | 126)
            frame.extend(struct.pack(">H", payload_len))
        else:
            frame.append(0x80 | 127)
            frame.extend(struct.pack(">Q", payload_len))
        
        # Mask key
        mask_key = struct.pack(">I", random.getrandbits(32))
        frame.extend(mask_key)
        
        # Маскирование payload
        masked_payload = bytearray(payload)
        for i in range(len(payload)):
            masked_payload[i] ^= mask_key[i % 4]
        
        frame.extend(masked_payload)
        return frame
    
    async def recv(self):
        """Получение сообщения"""
        if not self.connected:
            raise WebSocketConnectionClosed("WebSocket is not connected")
        
        try:
            message = await asyncio.wait_for(
                self._receive_message(), 
                self.receive_timeout
            )
            return message
            
        except asyncio.TimeoutError:
            raise
        except Exception as e:
            self.connected = False
            if self.on_error:
                self.on_error(e)
            raise WebSocketException(f"Receive failed: {e}")
    
    async def _receive_message(self):
        """Получение полного сообщения"""
        # Читаем заголовок фрейма
        header = await self._recv_exact(2)
        if not header:
            raise WebSocketConnectionClosed("Connection closed")
        
        fin = header[0] & 0x80
        opcode = header[0] & 0x0F
        masked = header[1] & 0x80
        payload_len = header[1] & 0x7F
        
        # Определяем реальную длину payload
        if payload_len == 126:
            extended_len = await self._recv_exact(2)
            payload_len = struct.unpack(">H", extended_len)[0]
        elif payload_len == 127:
            extended_len = await self._recv_exact(8)
            payload_len = struct.unpack(">Q", extended_len)[0]
        
        # Читаем маску если есть
        if masked:
            mask_key = await self._recv_exact(4)
        
        # Читаем данные
        payload = await self._recv_exact(payload_len)
        
        # Демаскируем если нужно
        if masked:
            payload = bytearray(payload)
            for i in range(len(payload)):
                payload[i] ^= mask_key[i % 4]
            payload = bytes(payload)
        
        # Обрабатываем по opcode
        if opcode == WS_OPCODE_TEXT:
            return payload.decode()
        elif opcode == WS_OPCODE_BINARY:
            return payload
        elif opcode == WS_OPCODE_PING:
            await self._send_pong(payload)
            return await self.recv()
        elif opcode == WS_OPCODE_CLOSE:
            await self._handle_close(payload)
            raise WebSocketConnectionClosed("Connection closed by server")
        else:
            return payload
    
    async def _recv_exact(self, num_bytes):
        """Чтение точного количества байт с обработкой EAGAIN"""
        data = b""
        start_time = time.ticks_ms()
        
        while len(data) < num_bytes:
            try:
                chunk = self.socket.recv(num_bytes - len(data))
                if chunk:
                    data += chunk
                else:
                    await asyncio.sleep(0.01)
            except OSError as e:
                if e.errno == 11:  # EAGAIN
                    await asyncio.sleep(0.01)
                else:
                    raise
            
            # Таймаут
            if time.ticks_diff(time.ticks_ms(), start_time) > self.receive_timeout * 1000:
                raise asyncio.TimeoutError("Receive timeout")
        
        return data
    
    async def _send_pong(self, payload):
        """Отправка Pong ответа"""
        try:
            frame = self._create_frame(payload, WS_OPCODE_PONG)
            await self._send_all(frame)
        except:
            pass
    
    async def _handle_close(self, payload):
        """Обработка close фрейма"""
        # Отправляем ответный close frame
        try:
            close_frame = self._create_frame(b"", WS_OPCODE_CLOSE)
            await self._send_all(close_frame)
        except:
            pass
        finally:
            self.connected = False
    
    async def close(self):
        """Закрытие соединения"""
        if not self.connected:
            return
        
        try:
            close_frame = self._create_frame(b"", WS_OPCODE_CLOSE)
            await self._send_all(close_frame)
        except:
            pass
        finally:
            self.connected = False
            if self.socket:
                self.socket.close()
                self.socket = None
            
            if self.on_close:
                self.on_close()
    
    async def run_forever(self):
        """Бесконечный цикл обработки сообщений"""
        if not self.on_message:
            raise WebSocketException("on_message callback not set")
        
        while self.connected:
            try:
                message = await self.recv()
                if message is not None:
                    self.on_message(message)
            except WebSocketConnectionClosed:
                break
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                if self.on_error:
                    self.on_error(e)
                else:
                    raise
            

ws = AsyncWebSocketClient()