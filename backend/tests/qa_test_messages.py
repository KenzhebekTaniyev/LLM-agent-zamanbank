import asyncio
from crud.messages import add_message, get_chat_history, clear_chat_history

async def test_messages():
    # Add user + assistant messages
    await add_message(1, "user", "Hello, I want to save for a new car.")
    await add_message(1, "assistant", "Sure! Let’s create a savings goal.")

    # Retrieve history
    history = await get_chat_history(1)
    for msg in history:
        print(f"[{msg.sender}] {msg.content}")

    # Clear chat
    deleted = await clear_chat_history(1)
    print(f"Deleted {deleted} messages")

asyncio.run(test_messages())
