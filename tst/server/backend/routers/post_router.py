from fastapi import APIRouter
from managers.connection_manager import manager
from models.message import WebSocketMessage, MessageType
import json
from datetime import datetime


post_router = APIRouter()

@post_router.post("/broadcast")
async def broadcast_message(message: str):
    """Отправить сообщение всем подключенным клиентам"""
    broadcast_msg = WebSocketMessage(
        type=MessageType.BROADCAST,
        content=message,
        sender="admin",
        timestamp=datetime.now().isoformat()
    )
    await manager.broadcast_message(broadcast_msg)
    return {"status": "message sent to all clients"}