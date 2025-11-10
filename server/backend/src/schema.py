from pydantic import BaseModel
from typing import Any, Optional
from enum import Enum

class WebSocketMessage (BaseModel):
    type:str
    message:str

class ClientData (BaseModel):
    device_id:str
    username:str
    usercar:Optional[str]
    usernumber:Optional[str]
    datestamp:str
    timestamp:str


# class DeviceInfo(BaseModel):
#     device_id:str
#     firmware_version:Optional[str]
#     username:str
#     usercar:Optional[str]
#     usercarnumber:Optional[str]