# app/crud/products.py
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError
from models import Product
from db import async_session


# 🏦 Create new product (e.g., deposit, credit, investment)
async def create_product(
    name: str,
    type: str,
    description: str = None,
    interest_rate: float = None,
    term_months: int = None,
    sharia_compliant: bool = False
):
    async with async_session() as session:
        try:
            product = Product(
                name=name,
                type=type,
                description=description,
                interest_rate=interest_rate,
                term_months=term_months,
                sharia_compliant=sharia_compliant
            )
            session.add(product)
            await session.commit()
            await session.refresh(product)
            return product
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 🔍 Get all products
async def get_products(limit: int = 50):
    async with async_session() as session:
        query = select(Product).limit(limit)
        result = await session.execute(query)
        return result.scalars().all()


# 📘 Get product by ID
async def get_product(product_id: int):
    async with async_session() as session:
        return await session.get(Product, product_id)


# 🧾 Update product details
async def update_product(product_id: int, **kwargs):
    async with async_session() as session:
        try:
            stmt = (
                update(Product)
                .where(Product.id == product_id)
                .values(**kwargs)
                .returning(Product.id)
            )
            result = await session.execute(stmt)
            await session.commit()
            row = result.fetchone()
            return bool(row)
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


# 🗑️ Delete a product
async def delete_product(product_id: int):
    async with async_session() as session:
        try:
            product = await session.get(Product, product_id)
            if not product:
                return None
            await session.delete(product)
            await session.commit()
            return True
        except SQLAlchemyError as e:
            await session.rollback()
            raise e
