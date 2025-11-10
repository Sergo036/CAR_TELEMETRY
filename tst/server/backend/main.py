from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.websocket import ws_router
from routers.get_router import get_router
from routers.post_router import post_router
from fastapi.staticfiles import StaticFiles


app = FastAPI(title="WebSocket Server", version="1.0.0")

# Статичные файлы (для демо страницы)
app.mount("/dist", StaticFiles(directory="../frontend/dist"), name="static")

# Подключаем роутеры
app.include_router(ws_router)
app.include_router(get_router)
app.include_router(post_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене заменить на конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="172.20.10.3", port=8000)