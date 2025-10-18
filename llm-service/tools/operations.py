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

# -------------------------------
# 🧍 USER TOOLS
# -------------------------------

@tool
def get_user_info(user_id: int):
    """Return basic user info (name, phone, balance, created_at)."""
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, phone, balance, created_at FROM users WHERE id = %s", (user_id,))
            user = cur.fetchone()
            return user or f"User {user_id} not found"


@tool
def get_user_balance(user_id: int):
    """Return total user balance."""
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT balance FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            return {"user_id": user_id, "balance": float(row[0])} if row else f"User {user_id} not found"


@tool
def update_user_info(user_id: int, field: str, value: str):
    """Update allowed user fields: name or phone."""
    if field not in {"name", "phone"}:
        return f"Field '{field}' cannot be updated."

    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE users SET {field} = %s WHERE id = %s RETURNING id, {field}", (value, user_id))
            row = cur.fetchone()
            conn.commit()
            return dict(zip(["id", field], row)) if row else f"User {user_id} not found"


# -------------------------------
# 💳 ACCOUNT TOOLS
# -------------------------------

@tool
def list_accounts(user_id: int):
    """List all accounts belonging to a user."""
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, type, balance, currency, product_id FROM accounts WHERE user_id = %s", (user_id,))
            return cur.fetchall()


@tool
def get_account_details(account_id: int):
    """Return account details with optional product info."""
    sql = """
        SELECT a.id AS account_id, a.type, a.balance, a.currency,
               p.name AS product, p.interest_rate, p.term_months
        FROM accounts a
        LEFT JOIN products p ON a.product_id = p.id
        WHERE a.id = %s
    """
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (account_id,))
            row = cur.fetchone()
            return row or f"Account {account_id} not found"


@tool
def transfer_between_accounts(user_id: int, from_id: int, to_id: int, amount: float, description: str = None):
    """Transfer funds between two accounts (creates a transaction and updates balances)."""
    if amount <= 0:
        return "Amount must be positive."

    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            # Check balances
            cur.execute("SELECT balance FROM accounts WHERE id = %s", (from_id,))
            row = cur.fetchone()
            if not row:
                return f"Source account {from_id} not found"
            if row["balance"] < amount:
                return f"Insufficient funds in account {from_id}"

            # Transfer
            cur.execute("UPDATE accounts SET balance = balance - %s WHERE id = %s", (amount, from_id))
            cur.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (amount, to_id))

            # Log transaction
            cur.execute("""
                INSERT INTO transactions (user_id, from_account_id, to_account_id, amount, category)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, created_at
            """, (user_id, from_id, to_id, amount, description or "Transfer"))
            tx = cur.fetchone()
            conn.commit()

            return {
                "transaction_id": tx["id"],
                "from_account": from_id,
                "to_account": to_id,
                "amount": amount,
                "description": description or "Transfer",
                "created_at": str(tx["created_at"])
            }


# -------------------------------
# 💸 TRANSACTION TOOLS
# -------------------------------

@tool
def add_transaction(user_id: int, from_account_id: int, to_account_id: int, amount: float, description: str = None):
    """Create a manual transaction between two accounts."""
    return transfer_between_accounts(user_id, from_account_id, to_account_id, amount, description)


# -------------------------------
# 🎯 GOAL TOOLS
# -------------------------------

@tool
def list_goals(user_id: int):
    """List all financial goals for a user."""
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, title, target_amount, current_amount, deadline
                FROM financial_goals WHERE user_id = %s
            """, (user_id,))
            return cur.fetchall()


@tool
def create_goal(user_id: int, title: str, target_amount: float, deadline: str = None):
    """Create a new financial goal."""
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO financial_goals (user_id, title, target_amount, current_amount, deadline)
                VALUES (%s, %s, %s, 0, %s)
                RETURNING id, title, target_amount, current_amount, deadline
            """, (user_id, title, target_amount, deadline))
            row = cur.fetchone()
            conn.commit()
            return row


@tool
def update_goal_progress(goal_id: int, amount: float):
    """Increase saved amount toward a goal."""
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE financial_goals
                SET current_amount = current_amount + %s
                WHERE id = %s
                RETURNING id AS goal_id, current_amount
            """, (amount, goal_id))
            row = cur.fetchone()
            conn.commit()
            return row or f"Goal {goal_id} not found"


# -------------------------------
# 📦 PRODUCT TOOLS
# -------------------------------

@tool
def list_products():
    """Return all financial products."""
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, type, interest_rate, term_months, sharia_compliant
                FROM products
            """)
            return cur.fetchall()


@tool
def get_product_details(product_id: int):
    """Get product details by ID."""
    with psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, type, description, interest_rate, term_months, sharia_compliant
                FROM products WHERE id = %s
            """, (product_id,))
            row = cur.fetchone()
            return row or f"Product {product_id} not found"
