# app/crud/knowledge.py
from sqlalchemy import select, func
from models import KnowledgeEmbedding
from db import async_session

# 🧩 Insert user-specific embedding
async def insert_knowledge(user_id: int, source: str, content: str, embedding: list[float], meta: dict = None):
    async with async_session() as session:
        row = KnowledgeEmbedding(
            user_id=user_id,
            source=source,
            content=content,
            embedding=embedding,
            meta=meta or {}
        )
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row


# 🔍 Search within this user's knowledge
async def search_knowledge(user_id: int, query_embedding: list[float], top_k: int = 3):
    async with async_session() as session:
        query = (
            select(
                KnowledgeEmbedding,
                func.cosine_distance(KnowledgeEmbedding.embedding, query_embedding).label("score")
            )
            .where(KnowledgeEmbedding.user_id == user_id)
            .order_by(func.cosine_distance(KnowledgeEmbedding.embedding, query_embedding))
            .limit(top_k)
        )
        result = await session.execute(query)
        rows = result.all()
        return [
            {
                "id": r[0].id,
                "source": r[0].source,
                "content": r[0].content,
                "meta": r[0].meta,
                "score": float(r[1]),
            }
            for r in rows
        ]


# 🗑️ Delete all embeddings for a user
async def clear_user_knowledge(user_id: int):
    async with async_session() as session:
        await session.execute(
            f"DELETE FROM knowledge_embeddings WHERE user_id = {user_id};"
        )
        await session.commit()
