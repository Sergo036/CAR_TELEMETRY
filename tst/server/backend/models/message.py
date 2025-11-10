from pydantic import BaseModel
from typing import Any, Optional
from enum import Enum


class MessageType(str, Enum):
    CONNECT = "connect"
    DISCONNECT = "disconnect"
    CHAT = "chat"
    BROADCAST = "broadcast"
    USER_LIST = "user_list"


class WebSocketMessage(BaseModel):
    type: MessageType
    content: Optional[Any] = None
    sender: Optional[str] = None
    timestamp: Optional[str] = None


# class DeviceData(BaseModel):
#     device_id:str
#     username:str
#     usercar:str
#     usernumber:str


class ClientData (BaseModel):
    connection_id:str
    device_id:str
    username:str
    usercar:Optional[str]
    usernumber:Optional[str]
    timestamp:str


# class ClientData(BaseModel):
#     client_id: str
#     device_id:str
#     username: Optional[str] = None
#     userNumber:Optional[str] = None
#     userCar:Optional[str] = None