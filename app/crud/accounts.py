# app/crud/accounts.py
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from models import Account, Product
from db import async_session


# 🏦 Create new account
async def create_account(user_id: int, product_id: int = None, type: str = "checking", balance: float = 0.0, currency: str = "KZT"):
    async with async_session() as session:
        try:
            account = Account(
                user_id=user_id,
                product_id=product_id,
                type=type,
                balance=balance,
                currency=currency
            )
            session.add(account)
            await session.commit()
            await session.refresh(account)
            return account
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 💰 Get all accounts for a user
async def get_accounts(user_id: int):
    async with async_session() as session:
        query = select(Account).where(Account.user_id == user_id)
        result = await session.execute(query)
        return result.scalars().all()


# 🔍 Get one account by ID
async def get_account(account_id: int):
    async with async_session() as session:
        return await session.get(Account, account_id)


# 💸 Update account balance (add/subtract)
async def update_balance(account_id: int, delta: float):
    async with async_session() as session:
        try:
            stmt = (
                update(Account)
                .where(Account.id == account_id)
                .values(balance=Account.balance + delta)
                .returning(Account.id, Account.balance)
            )
            result = await session.execute(stmt)
            await session.commit()
            row = result.fetchone()
            return {"id": row[0], "balance": float(row[1])} if row else None
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 🧾 Get product info for an account
async def get_account_with_product(account_id: int):
    async with async_session() as session:
        query = (
            select(Account, Product)
            .join(Product, Account.product_id == Product.id, isouter=True)
            .where(Account.id == account_id)
        )
        result = await session.execute(query)
        row = result.first()
        if not row:
            return None
        account, product = row
        return {
            "account_id": account.id,
            "type": account.type,
            "balance": float(account.balance),
            "currency": account.currency,
            "product": product.name if product else None,
            "interest_rate": float(product.interest_rate) if product and product.interest_rate else None,
            "term_months": product.term_months if product else None,
        }


# 🗑️ Delete account
async def delete_account(account_id: int):
    async with async_session() as session:
        try:
            account = await session.get(Account, account_id)
            if not account:
                return None
            await session.delete(account)
            await session.commit()
            return True
        except SQLAlchemyError as e:
            await session.rollback()
            raise e
