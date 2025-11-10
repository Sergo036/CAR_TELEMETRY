from fastapi import APIRouter
from src.ws_menager import menager

get_router = APIRouter()

@get_router.get('/')
async def main():
    return {"message":"ok"}

@get_router.get('/get-device')
async def get_connected_devices():
    device_list=menager.get_connected_clients()
    return {"conected_device_list":device_list}