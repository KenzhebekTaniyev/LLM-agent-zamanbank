import asyncio
from crud.transactions import create_transaction, get_transactions
from crud.accounts import create_account, get_accounts

async def test_transactions():
    # assume user 1 exists
    accs = await get_accounts(1)
    if len(accs) < 2:
        acc1 = await create_account(1, type="checking", balance=100000)
        acc2 = await create_account(1, type="deposit", balance=20000)
    else:
        acc1, acc2 = accs[:2]

    print(f"💳 From: {acc1.id} -> To: {acc2.id}")

    tx = await create_transaction(1, acc1.id, acc2.id, 5000, "Transfer to savings")
    print(f"✅ Transaction {tx.id}: {tx.description}")

    txs = await get_transactions(1)
    for t in txs:
        print(f"[{t.created_at}] {t.description}: {t.amount} KZT")

asyncio.run(test_transactions())
