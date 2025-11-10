from fastapi import APIRouter
from managers.connection_manager import manager
from fastapi.responses import FileResponse


get_router = APIRouter()


@get_router.get("/")
async def read_index():
    return FileResponse("../frontend/dist/index.html")

@get_router.get("/health")
async def health_check():
    """Проверка здоровья сервера"""
    return {"status": "healthy", "service": "websocket_server"}

@get_router.get("/clienst")
async def get_connected_clients():
    """Получить список подключенных клиентов"""
    clients = manager.get_connected_clients()
    return {
        "total_clients": manager.get_client_count(),
        "clients": clients
    }