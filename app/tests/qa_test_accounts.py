import asyncio
from crud.accounts import create_account, get_accounts, update_balance, get_account_with_product

async def test_accounts():
    acc = await create_account(user_id=1, type="checking", balance=100000)
    print(f"✅ Created account {acc.id} with {acc.balance} KZT")

    all_accs = await get_accounts(1)
    print("User accounts:", [a.id for a in all_accs])

    await update_balance(acc.id, -5000)
    print("💸 Deducted 5000")

    info = await get_account_with_product(acc.id)
    print("Account details:", info)

asyncio.run(test_accounts())
