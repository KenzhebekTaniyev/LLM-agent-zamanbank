# app/crud/users.py
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from models import User
from db import async_session

# 🧩 Create new user
async def create_user(name: str, phone: str = None):
    async with async_session() as session:
        try:
            user = User(name=name, phone=phone)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 🧠 Get user by ID
async def get_user(user_id: int):
    async with async_session() as session:
        result = await session.get(User, user_id)
        return result


# 🔍 Get all users
async def get_all_users(limit: int = 100):
    async with async_session() as session:
        query = select(User).limit(limit)
        result = await session.execute(query)
        return result.scalars().all()


# 💰 Get current balance
async def get_balance(user_id: int):
    async with async_session() as session:
        user = await session.get(User, user_id)
        return user.balance if user else None


# 💸 Update user balance (e.g., add or subtract money)
async def update_balance(user_id: int, delta: float):
    async with async_session() as session:
        try:
            stmt = (
                update(User)
                .where(User.id == user_id)
                .values(balance=User.balance + delta)
                .returning(User.id, User.balance)
            )
            result = await session.execute(stmt)
            await session.commit()
            row = result.fetchone()
            return {"id": row[0], "balance": float(row[1])} if row else None
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 🗑️ Delete user
async def delete_user(user_id: int):
    async with async_session() as session:
        try:
            user = await session.get(User, user_id)
            if not user:
                return None
            await session.delete(user)
            await session.commit()
            return True
        except SQLAlchemyError as e:
            await session.rollback()
            raise e
