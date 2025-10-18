# app/crud/messages.py
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from models import Message
from db import async_session


# 📨 Add new message (user or assistant)
async def add_message(
    user_id: int,
    sender: str,
    content: str,
    function_name: str = None,
    function_args: dict = None,
    function_result: dict = None
):
    async with async_session() as session:
        try:
            message = Message(
                user_id=user_id,
                sender=sender,
                content=content,
                function_name=function_name,
                function_args=function_args,
                function_result=function_result
            )
            session.add(message)
            await session.commit()
            await session.refresh(message)
            return message
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 💬 Get recent messages (chat history)
async def get_chat_history(user_id: int, limit: int = 20):
    async with async_session() as session:
        query = (
            select(Message)
            .where(Message.user_id == user_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        result = await session.execute(query)
        return list(reversed(result.scalars().all()))  # chronological order


# 🧹 Delete all messages (clear chat)
async def clear_chat_history(user_id: int):
    async with async_session() as session:
        try:
            query = select(Message).where(Message.user_id == user_id)
            result = await session.execute(query)
            messages = result.scalars().all()
            for msg in messages:
                await session.delete(msg)
            await session.commit()
            return len(messages)
        except SQLAlchemyError as e:
            await session.rollback()
            raise e
