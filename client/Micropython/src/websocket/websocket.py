import uasyncio as asyncio
import json

from src.websocket.async_websocket_client import ws
from src.websocket.ws_handlers import on_connect,on_message,on_error

from src.constants import WS_API_URL

ws.on_connect = on_connect
ws.on_message = on_message
ws.on_error = on_error

async def _ws_connect():
    try:
        print(f"Попытка подключения к websocket")
        asyncio.sleep(.1)
        await ws.connect(WS_API_URL)
        await ws.run_forever()
        return True
    except Exception as e:
        print(f"💥 Ошибка подключения к websocket: {e}! Reconect.")
        return False
    finally:
        await ws.close()
        return False
    
async def ws_start():
    ws_connected = False
    while not ws_connected:
        ws_connected = await _ws_connect()
        if not ws_connected:
            await asyncio.sleep(2)

    
    
    
    
    
    
    
    
    