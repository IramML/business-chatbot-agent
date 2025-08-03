from fastapi import APIRouter
from pydantic import BaseModel

from app.business_chatbot_agent import BusinessChatbotAgent

chat_router = APIRouter()

class ChatPayload(BaseModel):
    message: str
    history: list = []

@chat_router.post("/chat")
async def chat(payload: ChatPayload):
    agent = BusinessChatbotAgent()
    response = agent.invoke(payload.message, payload.history)
    return {"assistant": response}