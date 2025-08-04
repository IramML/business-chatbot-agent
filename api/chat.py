from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

from app.business_chatbot_agent import BusinessChatbotAgent
from app.conversations import ConversationRepository

chat_router = APIRouter(tags=["chat"])

# Singleton instances
_agent_instance = None
_conversation_repo = None

def get_agent():
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = BusinessChatbotAgent()
    return _agent_instance

def get_conversation_repo():
    global _conversation_repo
    if _conversation_repo is None:
        _conversation_repo = ConversationRepository()
    return _conversation_repo

class ChatPayload(BaseModel):
    message: str = Field(..., description="User message")
    conversation_id: Optional[int] = Field(None, description="Existing conversation ID to continue")

class ChatResponse(BaseModel):
    response: str
    conversation_id: int
    timestamp: str
    success: bool = True

class ErrorResponse(BaseModel):
    error: str
    success: bool = False

@chat_router.post("/chat", response_model=ChatResponse, responses={500: {"model": ErrorResponse}})
async def chat(payload: ChatPayload):
    """
    Send a message to the business chatbot agent.
    
    - **message**: The user's message
    - **conversation_id**: Optional ID to continue existing conversation
    """
    try:
        agent = get_agent()
        conversation_repo = get_conversation_repo()
        
        # Handle conversation persistence
        if payload.conversation_id:
            # Continue existing conversation
            conversation = conversation_repo.get(payload.conversation_id)
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
            
            # Add user message to conversation
            conversation.add_note(f"User: {payload.message}")
            conversation_repo.update(conversation)
            
            # Build chat history from conversation notes
            chat_history = _parse_conversation_notes(conversation.notes)
            conversation_id = payload.conversation_id
        else:
            # Start new conversation
            conversation = conversation_repo.create(f"User: {payload.message}")
            conversation_id = conversation.id
            chat_history = []
        
        # Get agent response
        response = agent.invoke(payload.message, chat_history)
        
        # Save agent response to conversation
        conversation = conversation_repo.get(conversation_id)
        conversation.add_note(f"Assistant: {response}")
        conversation_repo.update(conversation)
        
        return ChatResponse(
            response=response,
            conversation_id=conversation_id,
            timestamp=datetime.now().isoformat(),
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"error": str(e), "success": False}
        )

def _parse_conversation_notes(notes: str) -> List[Dict[str, str]]:
    """Parse conversation notes into chat history format"""
    if not notes:
        return []
    
    history = []
    lines = notes.split('\n')
    
    for line in lines:
        line = line.strip()
        if line.startswith('User: '):
            history.append({"role": "user", "content": line[6:]})
        elif line.startswith('Assistant: '):
            history.append({"role": "assistant", "content": line[11:]})
    
    return history

@chat_router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: int):
    """Get conversation history by ID"""
    try:
        conversation_repo = get_conversation_repo()
        conversation = conversation_repo.get(conversation_id)
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = _parse_conversation_notes(conversation.notes)
        
        return {
            "id": conversation.id,
            "started_at": conversation.started_at.isoformat(),
            "escalated": conversation.escalated,
            "messages": messages,
            "raw_notes": conversation.notes
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))