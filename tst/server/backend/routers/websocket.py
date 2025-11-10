from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from managers.connection_manager import manager
from models.message import WebSocketMessage, MessageType
import json
from datetime import datetime

ws_router = APIRouter()


@ws_router.websocket("/ws/{connection_id}")
async def websocket_endpoint(websocket: WebSocket,connection_id:str):
    # Подключаем клиента
    client_id = await manager.connect(websocket,connection_id)
    try:
        while True:
            data = await websocket.receive_text()
            print(data)
            if not manager.set_client_data(client_id,data):
                print("JSON message ERROR")

            
                
            
           
            # try:
            #     message_data = json.loads(data)
                
            # except json.JSONDecodeError:
            #     print("Ошибка: некорректный формат сообщения")

            
            # try:
            #     # Парсим сообщение
            #     message_data = json.loads(data)
            #     message = WebSocketMessage(**message_data)
            #     message.timestamp = datetime.now().isoformat()
            #     message.sender = manager.client_data[connected_client_id].username
                
            #     # Обрабатываем不同类型的 сообщений
            #     if message.type == MessageType.CHAT:
            #         # Отправляем сообщение всем клиентам
            #         await manager.broadcast_message(message)
                    
            #     elif message.type == MessageType.BROADCAST:
            #         # Широковещательное сообщение
            #         await manager.broadcast_message(message)
                    
            # except json.JSONDecodeError:
            #     # Если не удалось распарсить JSON, отправляем ошибку
            #     error_message = WebSocketMessage(
            #         type=MessageType.CHAT,
            #         content="Ошибка: некорректный формат сообщения",
            #         sender="system",
            #         timestamp=datetime.now().isoformat()
            #     )
            #     await manager.send_personal_message(error_message, connected_client_id)
                
    except WebSocketDisconnect:
        # Обрабатываем отключение клиента
        username = manager.disconnect(client_id)
        if username:
            # Уведомляем всех об отключении
            disconnect_message = WebSocketMessage(
                type=MessageType.DISCONNECT,
                content=f"{username} отключился",
                sender="system",
                timestamp=datetime.now().isoformat()
            )
            print(disconnect_message)
            # await manager.send_personal_message(disconnect_message,"master")
            # await manager.broadcast_message(disconnect_message)
            # await manager.send_user_list()

