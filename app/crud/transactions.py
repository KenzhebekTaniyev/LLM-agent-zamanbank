# app/crud/transactions.py
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from models import Transaction, Account
from db import async_session


# 💸 Create a transaction between two accounts
async def create_transaction(user_id: int, from_account_id: int, to_account_id: int, amount: float, description: str = None):
    if amount <= 0:
        raise ValueError("Transaction amount must be positive")

    async with async_session() as session:
        try:
            # Fetch both accounts
            from_acc = await session.get(Account, from_account_id)
            to_acc = await session.get(Account, to_account_id) if to_account_id else None

            if not from_acc:
                raise ValueError(f"Source account {from_account_id} not found")
            if to_account_id and not to_acc:
                raise ValueError(f"Destination account {to_account_id} not found")

            # Check balance
            if from_acc.balance < amount:
                raise ValueError(f"Insufficient funds in account {from_account_id}")

            # Update balances
            from_acc.balance -= amount
            if to_acc:
                to_acc.balance += amount

            # Log the transaction
            tx = Transaction(
                user_id=user_id,
                from_account_id=from_account_id,
                to_account_id=to_account_id,
                amount=amount,
                description=description or f"Transfer {amount} from {from_account_id} to {to_account_id}",
            )
            session.add(tx)
            await session.commit()
            await session.refresh(tx)
            return tx

        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 📜 Get all transactions for a user
async def get_transactions(user_id: int, limit: int = 20):
    async with async_session() as session:
        query = (
            select(Transaction)
            .where(Transaction.user_id == user_id)
            .order_by(Transaction.created_at.desc())
            .limit(limit)
        )
        result = await session.execute(query)
        return list(reversed(result.scalars().all()))  # chronological order


# 🔍 Get all transactions for a specific account
async def get_account_transactions(account_id: int, limit: int = 20):
    async with async_session() as session:
        query = (
            select(Transaction)
            .where(
                (Transaction.from_account_id == account_id)
                | (Transaction.to_account_id == account_id)
            )
            .order_by(Transaction.created_at.desc())
            .limit(limit)
        )
        result = await session.execute(query)
        return list(reversed(result.scalars().all()))


# 🗑️ Delete a transaction (rarely used)
async def delete_transaction(transaction_id: int):
    async with async_session() as session:
        tx = await session.get(Transaction, transaction_id)
        if not tx:
            return None
        await session.delete(tx)
        await session.commit()
        return True
