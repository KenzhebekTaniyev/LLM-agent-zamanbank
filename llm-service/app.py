# agent_db_search.py
"""
ZamanBank — Minimal Database Agent
----------------------------------
A lightweight LangChain ReAct-style agent that can:
 - List available DB columns
 - Run SELECT queries (read-only)
"""

import json
import psycopg2
from psycopg2.extras import RealDictCursor
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain.chat_models import ChatOpenAI  # ✅ works with 0.3.x
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

# -------------------------
# 🔧 PostgreSQL Connection
# -------------------------
DB_CONFIG = {
    "dbname": "zaman_ai",
    "user": "aiuser",
    "password": "aisecret",
    "host": "zaman_postgres",  # ✅ works from host machine
    "port": 5432,
}

# -------------------------
# 🧰 Tools
# -------------------------
@tool
def list_columns(_: str = "") -> str:
    """Return the available columns in users, accounts, and transactions tables."""
    return json.dumps({
        "users": ["id", "name", "email", "balance", "created_at"],
        "accounts": ["id", "user_id", "account_type", "balance", "created_at"],
        "transactions": ["id", "user_id", "amount", "category", "created_at"]
    }, indent=2, ensure_ascii=False)

@tool
def database_lookup(sql: str) -> str:
    """
    Execute a read-only SQL query.
    Allowed: SELECT queries only.
    Returns results as formatted JSON (max 10 rows).
    """
    sql = sql.strip()
    if not sql.lower().startswith("select"):
        return "❌ Error: Only SELECT queries are allowed."

    if "limit" not in sql.lower():
        sql += " LIMIT 10;"

    try:
        with psycopg2.connect(**DB_CONFIG) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql)
                rows = cur.fetchall()
                return json.dumps(rows, indent=2, ensure_ascii=False, default=str)
    except Exception as e:
        return f"⚠️ Database error: {e}"

# Register available tools
tools = [list_columns, database_lookup]

# -------------------------
# 🤖 LLM (vLLM backend)
# -------------------------
model = init_chat_model(
    "gpt-4o-mini",
    model_provider="openai",
    base_url="https://openai-hub.neuraldeep.tech/v1",
    api_key="sk-roG3OusRr0TLCHAADks6lw",
    temperature=0.0
)


# -------------------------
# 🧠 ReAct Agent
# -------------------------
agent = create_react_agent(
    model=model,
    tools=tools,
    state_modifier="You MUST always use the provided tools."
)


# -------------------------
app = FastAPI(title="Zaman LLM Service")

API_KEY = os.getenv("OPENAI_API_KEY", "")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://openai-hub.neuraldeep.tech/v1")

class ChatRequest(BaseModel):
    user_id: int
    message: str

@app.post("/ask")
def ask_llm(req: ChatRequest):
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": req.message}]})
        reply = result["messages"][-1].content
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
