import network
import uasyncio as asyncio
import time
from src.config import config

class WiFiManager:
    def __init__(self, timeout=10, check_interval=0):
        self.ssid = config.sta_ssid
        self.password = config.sta_password
        self.timeout = timeout
        self.check_interval = check_interval
        self.wlan = network.WLAN(network.STA_IF)
        self.wlan.active(False)
        self.is_connected = False
        
    async def connect(self):
        """Основная функция подключения к WiFi"""
        print(f"Попытка подключения к {self.ssid}")
        
        if not self.wlan.isconnected():
            self.wlan.active(False)
            asyncio.sleep(.2)
            self.wlan.active(True)
            self.wlan.connect(self.ssid, self.password)
            
            start_time = time.time()
            while not self.wlan.isconnected():
                if time.time() - start_time > self.timeout:
                    print("Таймаут подключения")
                    return False
                await asyncio.sleep(1)
                print(".", end="")
            
        self.is_connected = True
        print(f"\nПодключено к {self.ssid}")
        print(f"IP адрес: {self.wlan.ifconfig()[0]}")
        return True
    
    async def check_connection(self):
        """Проверка соединения"""
        return self.wlan.isconnected()
    
    async def auto_reconnect(self):
        """Основная функция автоматического переподключения"""
        while True:
            
            if not await self.check_connection():
                print("Соединение потеряно, переподключаемся...")
                self.is_connected = False
                await self.connect()
            else:
                if not self.is_connected:
                    self.is_connected = True
                    print("Соединение восстановлено")
            
            await asyncio.sleep(self.check_interval)



# import uasyncio as asyncio
# import network
# import time
# from src.config import config


# async def _connect(ssid,password,timeout=10):
#     sta = network.WLAN(network.STA_IF)
#     sta.active(False)
#     asyncio.sleep(.2)
#     sta.active(True)
    
#     if not sta.isconnected():
#         print(f'Connect to WiFi SSID "{ssid}"...',end="")
#         sta.connect(ssid,password)
        
        
#     start_time = time.time()
#     while not sta.isconnected():
#         if time.time() - start_time > timeout:
#             print(f'WiFi SSID: "{ssid}" connection has been failed!',end="")
#             return False
#         await asyncio.sleep(1)
#         print(".", end="")
        
#     print("")
#     return True

# async def wifi_connect():
#     wifi_connected = False
#     while not wifi_connected:
#         wifi_connected = await _connect(config.sta_ssid,config.sta_password)
#         if not wifi_connected:
#             await asyncio.sleep(10)
#         # print(f'Reconect to WiFi SSID: "{config.sta_ssid}"...',end="")
#     return wifi_connected


