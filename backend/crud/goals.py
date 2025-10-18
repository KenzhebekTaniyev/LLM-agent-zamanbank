# app/crud/goals.py
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from models import FinancialGoal
from db import async_session
import datetime

async def create_goal(user_id: int, title: str, target_amount: float, deadline: str = None):
    async with async_session() as session:
        try:
            deadline_date = None
            if deadline:
                if isinstance(deadline, str):
                    deadline_date = datetime.date.fromisoformat(deadline)
                elif isinstance(deadline, datetime.date):
                    deadline_date = deadline
                else:
                    raise ValueError("deadline must be a string (YYYY-MM-DD) or date object")

            goal = FinancialGoal(
                user_id=user_id,
                title=title,
                target_amount=target_amount,
                current_amount=0,
                deadline=deadline_date
            )
            session.add(goal)
            await session.commit()
            await session.refresh(goal)
            return goal
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 📈 Update progress (increase saved amount)
async def update_goal_progress(goal_id: int, amount_delta: float):
    async with async_session() as session:
        try:
            stmt = (
                update(FinancialGoal)
                .where(FinancialGoal.id == goal_id)
                .values(current_amount=FinancialGoal.current_amount + amount_delta)
                .returning(FinancialGoal.id, FinancialGoal.current_amount)
            )
            result = await session.execute(stmt)
            await session.commit()
            row = result.fetchone()
            return {"goal_id": row[0], "current_amount": float(row[1])} if row else None
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 🧾 Get all goals for a user
async def get_goals(user_id: int):
    async with async_session() as session:
        query = select(FinancialGoal).where(FinancialGoal.user_id == user_id)
        result = await session.execute(query)
        return result.scalars().all()


# 🔍 Get single goal by ID
async def get_goal(goal_id: int):
    async with async_session() as session:
        return await session.get(FinancialGoal, goal_id)


# 🗑️ Delete a goal
async def delete_goal(goal_id: int):
    async with async_session() as session:
        try:
            goal = await session.get(FinancialGoal, goal_id)
            if not goal:
                return None
            await session.delete(goal)
            await session.commit()
            return True
        except SQLAlchemyError as e:
            await session.rollback()
            raise e
