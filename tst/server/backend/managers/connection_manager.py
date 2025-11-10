import json
from typing import Dict, List
from fastapi import WebSocket
from models.message import ClientData, WebSocketMessage, MessageType
import uuid
from datetime import datetime

master_id = "master"


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.client_data: Dict[str, ClientData] = {}

    async def connect(self, websocket: WebSocket,connection_id:str=None):
        if not connection_id:
            connection_id = str(uuid.uuid4())
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        return connection_id
        
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            del self.client_data[client_id]
            # username = self.client_data[client_id].username
            
            # del self.client_data[client_id]
            return client_id
        return None

    async def send_personal_message(self, message: WebSocketMessage, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message.json())


    async def send_to_client(self, message: WebSocketMessage, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message.json())

    def get_connected_devices(self) -> List[ClientData]:
        return list(self.client_data.values())
    
    def set_client_data(self,client_id:str,data:str)-> List[ClientData]:
        try:
            device_data = json.loads(data)
            self.client_data[client_id]=ClientData(
                connection_id=client_id,
                device_id=device_data["device_id"],
                username=device_data["username"],
                usercar=device_data["usercar"],
                usernumber=device_data["usernumber"],
                timestamp=datetime.now().isoformat()
            )
            return True
        except json.JSONDecodeError:
            return False

    def get_client_count(self) -> int:
        return len(self.active_connections)


# Создаем глобальный экземпляр менеджера
manager = ConnectionManager()



# self.client_data[client_id] = ClientData(
        #     client_id=client_id,
        #     username=username or f"User_{client_id[:8]}"
        # )
        
        # Уведомляем о новом подключении
        # await self.broadcast_message(
        #     WebSocketMessage(
        #         type=MessageType.CONNECT,
        #         content=f"{self.client_data[client_id].username} подключился",
        #         sender="system",
        #         timestamp=datetime.now().isoformat()
        #     )
        # )
        
        # Отправляем обновленный список пользователей
        # await self.send_user_list()

        # if client_id !=master_id:
        #     await self.send_personal_message(
        #         WebSocketMessage(
        #             type=MessageType.CONNECT,
        #             content=f"{self.client_data[client_id].username} подключился",
        #             sender="system",
        #             timestamp=datetime.now().isoformat()
        #         ),master_id
        #     )

    # async def broadcast_message(self, message: WebSocketMessage):
    #     disconnected_clients = []
    #     for client_id, connection in self.active_connections.items():
    #         try:
    #             await connection.send_text(message.json())
    #         except Exception:
    #             disconnected_clients.append(client_id)
            # # Удаляем отключенных клиентов
        # for client_id in disconnected_clients:
        #     self.disconnect(client_id)

        # async def send_user_list(self):
    #     user_list = [
    #         {"client_id": data.client_id, "username": data.username}
    #         for data in self.client_data.values()
    #     ]
        
    #     message = WebSocketMessage(
    #         type=MessageType.USER_LIST,
    #         content=user_list,
    #         sender="system",
    #         timestamp=datetime.now().isoformat()
    #     )
        
    #     await self.broadcast_message(message)