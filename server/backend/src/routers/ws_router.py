from fastapi import APIRouter,WebSocket, WebSocketDisconnect
from src.ws_menager import menager
from src.schema import WebSocketMessage
import json

ws_router = APIRouter()

async def get_device_info(websocket:WebSocket,id):
    message = WebSocketMessage(
        type="INFO",
        message="Get device info"
    )
    await menager.send_personal_message(message,id)
    data = await websocket.receive_text()
    return data


@ws_router.websocket("/ws")
async def ws_main_endpoint(websocket: WebSocket):
    connected_client_id = await menager.connect(websocket)
    print(f"Connected client ID: {connected_client_id}")
    client_info = await websocket.receive_text()
    try:
        client_info = json.loads(client_info)
        menager.set_client_info(client_info,connected_client_id)
    except json.JSONDecodeError:
        print("JSON Error")
    try:
        while True:
            data = await websocket.receive_text()
            print(data)
        
    except WebSocketDisconnect:
        menager.disconnect(connected_client_id)
        print(f"Client with connection id: '{connected_client_id}' disconected")















        
    # try:
    #     client_info = await get_device_info(websocket,connected_client_id)
    #     try:
    #         client_info = json.loads(client_info)
    #         menager.set_client_info(client_info,connected_client_id)
    #     except json.JSONDecodeError:
    #         print("JSON Error")
    # except WebSocketDisconnect:
    #     menager.disconnect(connected_client_id)
    #     print(f"Client with connection id: '{connected_client_id}' disconected")

    # try:
    #     info = json.loads(device_info)
    #     try:
    #         connected_client_id = await menager.connect(websocket,info['device_id'])
    #         print(f"Connected client ID: {connected_client_id}")
    #         menager.set_client_info(connection_id=connected_client_id,data=device_info)
    #         while True:
    #           data = await websocket.receive_text()
    #           print(data)  
    #     except WebSocketDisconnect:
    #         menager.disconnect(connected_client_id)
    #         print(f"Client with connection id: '{connected_client_id}' disconected")

        
        
    # except json.JSONDecodeError:
    #     print('Error JSON loads')
    # connected_client_id = await menager.connect(websocket,connection_id)
    # try:
    #     print(f"Connected client ID: {connected_client_id}")
    #     message = WebSocketMessage(
    #         type="GET",
    #         message="Get device info"
    #     )
    #     await menager.send_personal_message(message,connected_client_id)
    #     device_info = await websocket.receive_text()
    #     menager.set_client_info(client_id=connected_client_id,data=device_info)
    # except WebSocketDisconnect:
    #     pass


    # async def get_device_info(websocket:WebSocket,id):
#     message = WebSocketMessage(
#         type="INFO",
#         message="Get device info"
#     )
#     await menager.send_personal_message(message,id)
#     data = await websocket.receive_text()
#     return data

    # await menager.send_personal_message(message={"message":"Get device info"},client_id=connected_client_id)
    # client_info = await websocket.receive_text()