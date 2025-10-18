#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import requests
from elasticsearch import Elasticsearch
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
API_KEY = os.getenv("OPENAI_API_KEY", "sk-roG3OusRr0TLCHAADks6lw")
EMBED_URL = "https://openai-hub.neuraldeep.tech/v1/embeddings"
MODEL = os.getenv("EMB_MODEL", "text-embedding-3-small")

def embed_text(text: str):
    """Call NeuralDeep embedding API."""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {"input": text, "model": MODEL}
    resp = requests.post(EMBED_URL, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()["data"][0]["embedding"]

def update_user_knowledge(user_id: str, summary: str):
    """Upsert a user’s knowledge entry."""
    es = Elasticsearch(ES_HOST)
    vector = embed_text(summary)

    doc = {
        "user_id": user_id,
        "knowledge_summary": summary,
        "knowledge_vector": vector,
        "updated_at": datetime.utcnow()
    }

    # deterministic ID per user to ensure single document per user
    es.index(index="user_knowledge", id=f"user_{user_id}", document=doc)
    print(f"✅ Updated knowledge for user {user_id}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python update_user_knowledge.py <user_id> '<new_summary>'")
        exit(1)

    uid, summary = sys.argv[1], sys.argv[2]
    update_user_knowledge(uid, summary)
