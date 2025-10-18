#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()

# ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ES_HOST = "http://localhost:9200"
EMB_DIM = int(os.getenv("EMB_DIM", 768))

MAPPING = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
    },
    "mappings": {
        "properties": {
            "user_id": {"type": "keyword"},
            "knowledge_summary": {"type": "text", "analyzer": "standard"},
            "knowledge_vector": {
                "type": "dense_vector",
                "dims": EMB_DIM,
                "index": True,
                "similarity": "cosine"
            },
            "updated_at": {"type": "date"}
        }
    }
}

def main():
    es = Elasticsearch(ES_HOST, request_timeout=30)
    index_name = "user_knowledge"

    if es.indices.exists(index=index_name):
        print(f"⚠️ Index '{index_name}' already exists, deleting it...")
        es.indices.delete(index=index_name)

    es.indices.create(index=index_name, body=MAPPING)
    print(f"✅ Index '{index_name}' created successfully.")

if __name__ == "__main__":
    main()
