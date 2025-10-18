import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import chat

from dotenv import load_dotenv
load_dotenv()  # will read .env in the current working dir

import logging

app = FastAPI(title="Law RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Content-Type"],
    max_age=86400,
)

# Mount routers
app.include_router(chat.router, prefix="/chat", tags=["chat"])