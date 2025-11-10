import uasyncio as asyncio
import json
from src.websocket.async_websocket_client import ws
from src.config import config 
from src.controller import cntrl

def on_connect():
    print("🎉 WebSocket успешно подключен!")
    asyncio.create_task(ws.send(config.client_info))
    asyncio.create_task(send_data())
    
def on_message(msg):
    print(f"📨 Принято сообщение от сервера: {msg}")
    try:
        command = json.loads(msg)
    except Exception as e:
        print(f"❌ Ошибка обработки сообщения от сервера: {e}. Сообщение: {msg}")
    
def on_error(err):
        print(f"❌ Ошибка websocket: {err}")


async def send_data():
     while ws.connected:
        await ws.send({
            "device_id":"12345",
            "data": cntrl.count
        })
        await asyncio.sleep(.5)