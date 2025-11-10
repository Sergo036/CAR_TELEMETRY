import uasyncio as asyncio
import network
import time
from src.config import config


async def _connect(ssid,password,timeout=10):
    sta = network.WLAN(network.STA_IF)
    sta.active(False)
    asyncio.sleep(.2)
    sta.active(True)
    
    if not sta.isconnected():
        print(f'Connect to WiFi SSID "{ssid}"...',end="")
        sta.connect(ssid,password)
        
    start_time = time.time()
    while not sta.isconnected():
        if time.time() - start_time > timeout:
            print(f'WiFi SSID: "{ssid}" connection has been failed!',end="")
            return False
        await asyncio.sleep(1)
        print(".", end="")
        
    print("")
        
    return True

async def wifi_connect():
    wifi_connected = False
    while not wifi_connected:
        wifi_connected = await _connect(config.sta_ssid,config.sta_password)
        if not wifi_connected:
            await asyncio.sleep(10)
        # print(f'Reconect to WiFi SSID: "{config.sta_ssid}"...',end="")
    return wifi_connected


