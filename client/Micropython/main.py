import uasyncio as asyncio

from src.controller import cntrl
from src.websocket.websocket import ws_start
from src.wifi_menager import wifi_connect


async def main ():
    tasks = [
        asyncio.create_task(cntrl.start())
        ]
    await asyncio.sleep(.5)

    if await wifi_connect():
        tasks.append(asyncio.create_task(ws_start()))
        asyncio.sleep(.5)

    try:
        await asyncio.gather(*tasks)
    except KeyboardInterrupt:
        for task in tasks:
            task.cancel()
        await asyncio.sleep(1)
    
        
           

    
    
        

    
    


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
        