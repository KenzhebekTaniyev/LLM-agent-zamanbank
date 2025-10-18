import os
import httpx
from fastapi import APIRouter, HTTPException, Query, Form
from pydantic import BaseModel
from elasticsearch import Elasticsearch

router = APIRouter()

# --- ENV CONFIG ---
ES_HOST = os.getenv("ELASTICSEARCH_HOST", "http://zaman_elasticsearch:9200")
EMBED_API = os.getenv("EMBED_API_URL", "https://openai-hub.neuraldeep.tech/v1/embeddings")
API_KEY = os.getenv("OPENAI_API_KEY", "sk-roG3OusRr0TLCHAADks6lw")

# --- Elasticsearch client ---
es = Elasticsearch(ES_HOST, verify_certs=False, request_timeout=30)


# =====================================================
# 1️⃣ Health check
# =====================================================
@router.get("/health")
async def elastic_health():
    """Check Elasticsearch cluster health."""
    try:
        health = es.cluster.health()
        return {"status": health["status"], "cluster_name": health["cluster_name"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# 2️⃣ Create/update user knowledge (upsert)
# =====================================================
class KnowledgeBody(BaseModel):
    knowledge_summary: str

@router.post("/update_knowledge/{user_id}")
async def update_knowledge(user_id: int, body: KnowledgeBody):
    """
    Create or update a user's knowledge record.
    - Accepts JSON: {"knowledge_summary": "..."}
    - Generates embedding via NeuralDeep API
    - Saves to 'user_knowledge' index
    """
    try:
        summary = body.knowledge_summary.strip()
        if not summary:
            raise HTTPException(status_code=400, detail="Knowledge summary cannot be empty.")

        # --- Generate embedding ---
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                EMBED_API,
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json",
                },
                json={"model": "text-embedding-3-small", "input": summary},
            )
            resp.raise_for_status()
            vector = resp.json()["data"][0]["embedding"]

        # --- Upsert document ---
        es.update(
            index="user_knowledge",
            id=str(user_id),
            body={
                "doc": {
                    "user_id": user_id,
                    "knowledge_summary": summary,
                    "knowledge_vector": vector,
                },
                "doc_as_upsert": True,
            },
        )

        return {"message": f"✅ Knowledge upserted for user {user_id}"}

    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Embedding API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# 3️⃣ Get knowledge by user_id
# =====================================================
@router.get("/get_knowledge/{user_id}")
async def get_knowledge(user_id: int):
    """
    Retrieve a user's stored knowledge summary and vector.
    """
    try:
        res = es.get(index="user_knowledge", id=str(user_id))
        source = res["_source"]
        return {
            "user_id": source["user_id"],
            "knowledge_summary": source["knowledge_summary"],
        }
    except Exception:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found in index")


# =====================================================
# 4️⃣ Find similar users (hybrid BM25 + vector search)
# =====================================================
@router.get("/similar_users/{user_id}")
async def similar_users(user_id: int, top_k: int = Query(5, ge=1, le=20)):
    """
    Finds top-N similar users by combining:
    - Vector similarity (cosine)
    - Text relevance (BM25)
    """
    try:
        # --- Step 1: Fetch user's embedding & text ---
        doc = es.get(index="user_knowledge", id=str(user_id))["_source"]
        base_vector = doc["knowledge_vector"]
        base_summary = doc["knowledge_summary"]

        # --- Step 2: Hybrid search ---
        query = {
            "size": top_k,
            "query": {
                "script_score": {
                    "query": {
                        "bool": {
                            "must_not": [{"term": {"user_id": user_id}}],
                            "should": [{"match": {"knowledge_summary": base_summary}}],
                        }
                    },
                    "script": {
                        "source": "cosineSimilarity(params.query_vector, 'knowledge_vector') + 1.0",
                        "params": {"query_vector": base_vector},
                    },
                }
            },
            "_source": ["user_id", "knowledge_summary"],
        }

        res = es.search(index="user_knowledge", body=query)
        hits = res["hits"]["hits"]

        # --- Step 3: Format result list ---
        results = [
            {
                "user_id": hit["_source"]["user_id"],
                "summary": hit["_source"]["knowledge_summary"],
                "score": hit["_score"],
            }
            for hit in hits
        ]

        return {
            "query_user_id": user_id,
            "similar_count": len(results),
            "similar_users": results,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# 5️⃣ Initialize user knowledge (first-time setup)
# =====================================================
@router.post("/init_knowledge/{user_id}")
async def init_knowledge(user_id: int, body: KnowledgeBody):
    """
    Performs first-time setup:
    - Calls update_knowledge() to store the summary + embeddings
    - Creates initial financial goals for the user
    """
    try:
        # Step 1️⃣: Reuse update_knowledge to create knowledge record
        await update_knowledge(user_id, body)

        # Step 2️⃣: Generate mock or default financial goals
        default_goals = [
            {
                "title": "💰 Build Emergency Fund",
                "target_amount": 500000,
                "deadline": "2026-01-01",
                "status": "in_progress",
            },
            {
                "title": "🏠 Save for Apartment Downpayment",
                "target_amount": 20000000,
                "deadline": "2028-06-01",
                "status": "planned",
            },
            {
                "title": "📈 Start Investment Portfolio",
                "target_amount": 1000000,
                "deadline": "2027-01-01",
                "status": "planned",
            },
        ]

        # Step 3️⃣: Return confirmation message
        return {
            "message": f"✅ User {user_id} initialized successfully.",
            "knowledge_summary": body.knowledge_summary,
            "financial_goals": default_goals,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))