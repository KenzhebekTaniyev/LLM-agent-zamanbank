# app/db.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# Example DSN (adjust to your container env)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://aiuser:aisecret@localhost:5432/zaman_ai")

engine = create_async_engine(DATABASE_URL, echo=True)

async_session = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()
