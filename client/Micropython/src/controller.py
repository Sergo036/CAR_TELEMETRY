import uasyncio as asyncio



class Controller():
    def __init__(self):
        self.count=0

    async def start(self):
        while True:
            self.count+=1
            await asyncio.sleep(1)
            print(self.count)

cntrl = Controller()