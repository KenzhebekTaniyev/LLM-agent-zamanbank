# app/routers/chat.py
import os
import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from crud.messages import add_message, get_chat_history

router = APIRouter()

# --- ENV VARIABLES ---
API_BASE = "https://openai-hub.neuraldeep.tech/v1"
API_KEY = os.getenv("OPENAI_API_KEY", "sk-roG3OusRr0TLCHAADks6lw")

# --- Request & Response Schemas ---
class ChatRequest(BaseModel):
    user_id: int
    message: str

class ChatResponse(BaseModel):
    user_id: int
    reply: str


# --- Helper: call your LLM API ---
async def call_llm_api(prompt: str) -> str:
    """
    Sends the prompt to NeuralDeep OpenAI-compatible endpoint.
    """
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": "gpt-4o-mini",  # use your available model name
        "messages": [
            {"role": "system", "content": "You are Zaman AI — a helpful financial assistant."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(f"{API_BASE}/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            reply = data["choices"][0]["message"]["content"].strip()
            return reply
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail=f"LLM API Error: {str(e)}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Unexpected Error: {str(e)}")


# --- Main Chat Endpoint ---
@router.post("/ask", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    1️⃣ Save user message to DB
    2️⃣ Call LLM
    3️⃣ Save assistant reply
    4️⃣ Return reply
    """
    # 1. Save user message
    await add_message(user_id=request.user_id, sender="user", content=request.message)

    # 2. Generate response from LLM
    reply = await call_llm_api(request.message)

    # 3. Save assistant message
    await add_message(user_id=request.user_id, sender="assistant", content=reply)

    # 4. Return to client
    return ChatResponse(user_id=request.user_id, reply=reply)
