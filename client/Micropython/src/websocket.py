import uasyncio as asyncio
import json
from src.async_websocket_client import AsyncWebSocketClient
from src.config import config 

async def ws_start():
    
    ws = AsyncWebSocketClient()
    
    def on_connect():
        print("🎉 WebSocket успешно подключен!")
        asyncio.create_task(ws.send(config.client_info))
    
    def on_message(msg):
        print(f"📨 Принято сообщение от сервера: {msg}")
        try:
            command = json.loads(msg)
        except Exception as e:
            print(f"❌ Ошибка обработки сообщения от сервера: {e}. Сообщение: {msg}")
    
    def on_error(err):
        print(f"❌ Ошибка websocket: {err}")
    
    ws.on_connect = on_connect
    ws.on_message = on_message
    ws.on_error = on_error
    
    
    try:
        await ws.connect('ws://172.20.10.3:8000/ws')
        await ws.run_forever()
        
        
    except Exception as e:
        print(f"💥 Ошибка подключения к websocket: {e}")
    finally:
        await ws.close()