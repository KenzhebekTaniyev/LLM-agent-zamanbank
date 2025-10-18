import asyncio
from crud.products import create_product, get_products, update_product, delete_product

async def test_products():
    # Create sample product
    p = await create_product(
        name="Standard Deposit",
        type="deposit",
        description="6-month KZT savings account",
        interest_rate=5.2,
        term_months=6,
        sharia_compliant=False
    )
    print(f"✅ Created product {p.id}: {p.name} ({p.type})")

    # Get all
    prods = await get_products()
    print(f"📋 Available products: {[x.name for x in prods]}")

    # Update interest rate
    await update_product(p.id, interest_rate=6.0)
    print(f"🔁 Updated interest rate for product {p.id}")

    # Delete
    await delete_product(p.id)
    print(f"🗑️ Deleted product {p.id}")

asyncio.run(test_products())
