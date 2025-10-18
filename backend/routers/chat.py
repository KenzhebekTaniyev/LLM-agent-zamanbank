# app/routers/chat.py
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

# --- Request & Response Schemas ---
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

def get_current_user_id(request: Request) -> int:
    user_id = request.cookies.get("user_id")
    if not user_id:
        return 1
        # raise HTTPException(status_code=401, detail="User not logged in")
    return int(user_id)


# # --- Helper: call your LLM API ---
# async def call_llm_api(prompt: str) -> str:
#     """
#     Sends the prompt to NeuralDeep OpenAI-compatible endpoint.
#     """
#     headers = {
#         "Authorization": f"Bearer {API_KEY}",
#         "Content-Type": "application/json",
#     }

#     payload = {
#         "model": "gpt-4o-mini",  # use your available model name
#         "messages": [
#             {"role": "system", "content": "You are Zaman AI — a helpful financial assistant."},
#             {"role": "user", "content": prompt},
#         ],
#         "temperature": 0.7,
#     }

#     async with httpx.AsyncClient(timeout=60.0) as client:
#         try:
#             resp = await client.post(f"{API_BASE}/chat/completions", headers=headers, json=payload)
#             resp.raise_for_status()
#             data = resp.json()
#             reply = data["choices"][0]["message"]["content"].strip()
#             return reply
#         except httpx.HTTPError as e:
#             raise HTTPException(status_code=500, detail=f"LLM API Error: {str(e)}")
#         except Exception as e:
#             raise HTTPException(status_code=500, detail=f"Unexpected Error: {str(e)}")

async def call_llm_api(prompt: str, user_id: int) -> str:
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(LLM_URL, json={"user_id": user_id, "message": prompt})
        resp.raise_for_status()
        return resp.json()["reply"]
    
# --- Main Chat Endpoint ---
@router.post("/ask", response_model=ChatResponse)
async def chat_endpoint(request: Request, data: ChatRequest):
    user_id = get_current_user_id(request)

    await add_message(user_id=user_id, sender="user", content=data.message)

    reply = await call_llm_api(data.message, user_id=user_id)
    await add_message(user_id=user_id, sender="assistant", content=reply)

    return ChatResponse(reply=reply)