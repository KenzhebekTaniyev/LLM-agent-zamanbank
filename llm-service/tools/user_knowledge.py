import httpx
from langchain.tools import tool

BASE_URL = "http://zaman_backend:8000/api"

# =====================================================
# 1️⃣ Get stored user knowledge
# =====================================================
@tool
def get_user_knowledge(user_id: int) -> str:
    """Retrieve the stored knowledge summary of a specific user."""
    try:
        url = f"{BASE_URL}/get_knowledge/{user_id}"
        resp = httpx.get(url, timeout=30.0)
        if resp.status_code == 404:
            return f"⚠️ User {user_id} has no stored knowledge."
        resp.raise_for_status()
        data = resp.json()
        return f"🧠 User {data['user_id']} knowledge summary:\n{data['knowledge_summary']}"
    except Exception as e:
        return f"❌ Error fetching user knowledge: {str(e)}"


# =====================================================
# 2️⃣ Create or update user knowledge
# =====================================================
@tool
def update_user_knowledge(user_id: int, knowledge_summary: str) -> str:
    """
    Create or update a user's knowledge record.
    - Automatically generates embeddings on the backend.
    - Returns success message.
    """
    try:
        url = f"{BASE_URL}/update_knowledge/{user_id}"
        payload = {"knowledge_summary": knowledge_summary}
        resp = httpx.post(url, json=payload, timeout=60.0)
        resp.raise_for_status()
        return resp.json().get("message", f"✅ Knowledge updated for user {user_id}")
    except Exception as e:
        return f"❌ Error updating knowledge: {str(e)}"


# =====================================================
# 3️⃣ Find similar users
# =====================================================
@tool
def find_similar_users(user_id: int, top_k: int = 5) -> str:
    """
    Find top-N users with similar knowledge to the given user.
    Combines vector similarity (cosine) and text relevance (BM25).
    """
    try:
        url = f"{BASE_URL}/similar_users/{user_id}?top_k={top_k}"
        resp = httpx.get(url, timeout=30.0)
        resp.raise_for_status()
        data = resp.json()
        if not data.get("similar_users"):
            return f"⚠️ No similar users found for user {user_id}."
        text = f"🔍 Similar users to {user_id}:\n"
        for u in data["similar_users"]:
            text += f"- user_id: {u['user_id']} | score: {u['score']:.3f}\n  summary: {u['summary']}\n"
        return text
    except Exception as e:
        return f"❌ Error finding similar users: {str(e)}"
