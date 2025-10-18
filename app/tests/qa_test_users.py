from crud.users import create_user, get_balance, update_balance
import asyncio

async def test():
    user = await create_user("Aruzhan", "+77011234567")
    print("Created:", user.id, user.name)

    bal = await get_balance(user.id)
    print("Balance before:", bal)

    await update_balance(user.id, +5000)
    print("Added 5000")

    new_bal = await get_balance(user.id)
    print("Balance after:", new_bal)

asyncio.run(test())
