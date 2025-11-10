from fastapi import APIRouter
from src.routers.get_router import get_router
from src.routers.post_router import post_router
from src.routers.ws_router import ws_router

routers = APIRouter()
routers.include_router(get_router)
routers.include_router(post_router)
routers.include_router(ws_router)