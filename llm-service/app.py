# agent_db_search.py
"""
ZamanBank — Minimal Database Agent
----------------------------------
A lightweight LangChain ReAct-style agent that can:
 - List available DB columns
 - Run SELECT queries (read-only)
"""
import os
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


from tools.operations import (
    get_user_info,
    get_user_balance,
    update_user_info,
    list_accounts,
    get_account_details,
    transfer_between_accounts,
    add_transaction,
    list_goals,
    create_goal,
    update_goal_progress,
    list_products,
    get_product_details,
)
from tools.db_lookup import list_columns, database_lookup
from tools.zaman_info import get_zaman_bank_info
from tools.user_knowledge import (
    get_user_knowledge,
    update_user_knowledge,
    find_similar_users,
)

# Register available tools
tools = [
    # basic zaman bank info
    get_zaman_bank_info,

    # db_lookup tools
    list_columns,
    database_lookup,

    # operation tools
    get_user_info,
    get_user_balance,
    update_user_info,
    list_accounts,
    get_account_details,
    transfer_between_accounts,
    add_transaction,
    list_goals,
    create_goal,
    update_goal_progress,
    list_products,
    get_product_details,

    # user knowledge tools
    get_user_knowledge,
    update_user_knowledge,
    find_similar_users,
]


# -------------------------
# 🤖 LLM (vLLM backend)
# -------------------------
API_KEY = os.getenv("OPENAI_API_KEY", "")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://openai-hub.neuraldeep.tech/v1")

model = init_chat_model(
    "gpt-4o-mini",
    model_provider="openai",
    base_url=BASE_URL,
    api_key=API_KEY,
    temperature=0.0
)

# -------------------------
# 🧠 ReAct Agent
# -------------------------
agent = create_react_agent(
    model=model,
    tools=tools,
    state_modifier=(
        "Вы — ассистент ZamanBank.\n"
        "Используйте доступные инструменты для получения и управления информацией о счетах пользователей, транзакциях, целях и продуктах.\n"
        "Если пользователь запрашивает информацию, требующую доступа к базе данных, вызывайте соответствующий инструмент.\n"
        "Никогда не придумывайте числовые значения; всегда используйте инструменты для получения реальных данных."
    )
)

# -------------------------
# 🚀 FastAPI App
# -------------------------
app = FastAPI(title="Zaman LLM Service")

# --- Request Schema ---
class ChatRequest(BaseModel):
    user_id: int
    message: str
    history: list[dict] = []

@app.post("/ask")
def ask_llm(req: ChatRequest):
    """
    Call LangGraph agent with user message + chat history.
    """
    try:
        # Build messages list (context + new question)
        messages = req.history + [
            {"role": "user", "content": f"user_id: {req.user_id}, message: {req.message}"}
        ]

        # Run agent synchronously (for now)
        result = agent.invoke({"messages": messages})

        reply = result["messages"][-1].content
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))