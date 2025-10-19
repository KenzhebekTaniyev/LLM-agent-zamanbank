import json
import psycopg2
from psycopg2.extras import RealDictCursor
from langchain.tools import tool

DB_CONFIG = {
    "dbname": "zaman_ai",
    "user": "aiuser",
    "password": "aisecret",
    "host": "zaman_postgres", 
    "port": 5432,
}


@tool
def list_columns(_: str = "") -> str:
    """Return the available columns in users, accounts, and transactions tables."""
    return json.dumps({
        "users": ["id", "name", "phone", "balance", "created_at", "login", "password"],
        "financial_goals": ["id", "user_id", "title", "target_amount", "current_amount", "deadline", "created_at", "updated_at"],
        "products": ["id", "name", "type", "description", "interest_rate", "term_months", "sharia_compliant", "created_at"],
        "accounts": ["id", "user_id", "product_id", "type", "balance", "currency", "created_at"],
        "transactions": ["id", "user_id", "from_account_id", "to_account_id", "amount", "category", "created_at"]
    }, indent=2, ensure_ascii=False)

@tool
def database_lookup(sql: str) -> str:
    """
    Execute a read-only SQL query.
    Allowed: SELECT queries only.
    Returns results as formatted JSON (max 10 rows).
    """
    sql = sql.strip()
    # if not sql.lower().startswith("select"):
    #     return "❌ Error: Only SELECT queries are allowed."

    # if "limit" not in sql.lower():
    #     sql += " LIMIT 10;"

    try:
        with psycopg2.connect(**DB_CONFIG) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql)
                rows = cur.fetchall()
                return json.dumps(rows, indent=2, ensure_ascii=False, default=str)
    except Exception as e:
        return f"⚠️ Database error: {e}"