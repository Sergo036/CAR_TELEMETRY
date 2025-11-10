import socket
from fastapi import FastAPI
from src.routers import routers
from zeroconf import ServiceInfo,Zeroconf

app = FastAPI(
        title="Car telemetry Server", 
        version="0.0.1",
        docs_url='/docs',
        redoc_url='/redoc',
        )
app.include_router(routers)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="172.20.10.3", port=8000)