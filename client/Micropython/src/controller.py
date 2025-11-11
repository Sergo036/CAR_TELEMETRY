import uasyncio as asyncio
import time
from src.websocket.async_websocket_client import ws
from src.black_box import black_box
from src.config import config



class Controller():
    def __init__(self):
        self.count=0
        self.id = config.mac_hex[-8:]
        self.msg=[]

    def _get_accel_and_angle(self):
        accel="20"
        angle="34"
        return [accel,angle]

    def _get_geo(self):
        geo_a = "45.12345'"
        geo_b = "45.12345'"
        speed = "100"
        return [geo_a,geo_b,speed]


    def _get_time_shtamp(self):
        local_time = time.localtime()

        formatted = "{:04d}{:02d}{:02d}{:02d}{:02d}{:02d}".format(
            local_time[0], local_time[1], local_time[2],
            local_time[3], local_time[4], local_time[5]
        )
        return formatted

    

    def _create_message(self):
        self.msg=[
            self._get_time_shtamp(),
            self.id,self._get_geo()[0],
            self._get_geo()[1],
            self._get_geo()[2],
            self._get_accel_and_angle()[0],
            self._get_accel_and_angle()[1]]
        
    
    # def get_msg(self):
    #     return 


    async def start(self):
        while True:
            self._create_message()
            await asyncio.sleep(1)
            if not ws.connected:
                black_box.write(str(self.msg))

            # print(self._create_message())

cntrl = Controller()