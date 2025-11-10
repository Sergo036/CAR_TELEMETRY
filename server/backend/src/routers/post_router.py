from fastapi import APIRouter

post_router = APIRouter()

@post_router.post("/set")
async def post():
    return {"posted":"ok"}