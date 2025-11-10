import json
from typing import Dict, List
from fastapi import WebSocket
from src.schema import ClientData,WebSocketMessage
import uuid
from datetime import datetime

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.clients_data: Dict[str, ClientData] = {}
    
    async def connect(self, websocket: WebSocket):
        connection_id = str(uuid.uuid4())
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        return connection_id
    
    def disconnect(self, connection_id: str):
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
            del self.clients_data[connection_id]
    
    async def send_personal_message(self, message: json, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(json.dumps(message))

    
    def get_connected_clients(self) -> List[ClientData]:
        return list(self.clients_data.values())
    
    def set_client_info(self,data:json,connection_id:str):
        self.clients_data[connection_id]=ClientData(
            device_id=data["device_id"],
            username=data["username"],
            usercar= data.get("usercar",None),
            usernumber=data.get("usernumber",None),
            datestamp=datetime.now().strftime("%d-%m-%Y"),
            timestamp=datetime.now().strftime("%H:%M:%S")
        )
        
    


menager = ConnectionManager()


# try:
        #     device_data = json.loads(data)
        #     self.clients_data[connection_id]=ClientData(
        #     device_id=device_data["device_id"],
        #     username=device_data["username"],
        #     usercar= device_data.get("usercar",None),
        #     usernumber=device_data.get("usernumber",None),
        #     datestamp=datetime.now().strftime("%d-%m-%Y"),
        #     timestamp=datetime.now().strftime("%H:%M:%S")
        # )
        #     return True
        # except json.JSONDecodeError:
        #     return False
