import uasyncio as asyncio

from src.controller import cntrl
from src.websocket.websocket import ws_start
from src.wifi_menager import WiFiManager


async def main ():
    wifi_manager = WiFiManager(timeout=10, check_interval=1)
    tasks = [asyncio.create_task(cntrl.start())]
    await wifi_manager.connect()
    asyncio.create_task(wifi_manager.auto_reconnect())
    await asyncio.sleep(.1)
    if wifi_manager.is_connected:
        tasks.append(asyncio.create_task(ws_start()))
        await asyncio.sleep(.1)
    try:
        await asyncio.gather(*tasks)
    except KeyboardInterrupt:
        for task in tasks:
            task.cancel()
        await asyncio.sleep(1)


    # if await wifi_connect():
    #     tasks.append(asyncio.create_task(ws_start()))
    #     await asyncio.sleep(.1)

    # try:
    #     await asyncio.gather(*tasks)
    # except KeyboardInterrupt:
    #     for task in tasks:
    #         task.cancel()
    #     await asyncio.sleep(1)
    
        
           

    
    
        

    
    


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
        