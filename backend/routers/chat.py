import os
import httpx
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from crud.messages import add_message, get_chat_history

router = APIRouter()

# --- ENV VARIABLES ---
API_BASE = "https://openai-hub.neuraldeep.tech/v1"
API_KEY = os.getenv("OPENAI_API_KEY", "sk-roG3OusRr0TLCHAADks6lw")
LLM_URL = os.getenv("LLM_URL", "http://zaman_llm:8090/ask")

# --- Schemas ---
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

# --- Helper: Get current user ID ---
def get_current_user_id(request: Request) -> int:
    user_id = request.cookies.get("user_id")
    if not user_id:
        return 1  # default for testing
    return int(user_id)

# --- Helper: Call LLM API ---
async def call_llm_api(prompt: str, user_id: int, history: list[dict]) -> str:
    payload = {
        "user_id": user_id,
        "message": prompt,
        "history": history,  # include chat context
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(LLM_URL, json=payload)
        resp.raise_for_status()
        return resp.json()["reply"]

# --- Main Chat Endpoint ---
@router.post("/ask", response_model=ChatResponse)
async def chat_endpoint(request: Request, data: ChatRequest):
    user_id = get_current_user_id(request)

    # 1️⃣ Save user message
    await add_message(user_id=user_id, sender="user", content=data.message)

    # 2️⃣ Retrieve last 4 messages (2 user–assistant pairs)
    messages = await get_chat_history(user_id=user_id, limit=6)
    # Sort oldest → newest if not already
    messages = sorted(messages, key=lambda m: m.created_at)

    # 3️⃣ Convert to LLM format
    history = [{"role": m.sender, "content": m.content} for m in messages]

    # 4️⃣ Call LLM with context
    reply = await call_llm_api(data.message, user_id=user_id, history=history)

    # 5️⃣ Save assistant reply
    await add_message(user_id=user_id, sender="assistant", content=reply)

    return ChatResponse(reply=reply)
