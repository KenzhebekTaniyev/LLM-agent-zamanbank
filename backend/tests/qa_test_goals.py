import asyncio
from crud.goals import create_goal, update_goal_progress, get_goals, delete_goal

async def test_goals():
    goal = await create_goal(1, "Buy new laptop", 600000, "2026-01-01")
    print(f"✅ Created goal {goal.id}: {goal.title} / target {goal.target_amount}")

    progress = await update_goal_progress(goal.id, 25000)
    print(f"💰 Added progress: {progress}")

    goals = await get_goals(1)
    for g in goals:
        print(f"🎯 {g.title} — {g.current_amount}/{g.target_amount}")

    await delete_goal(goal.id)
    print("🗑️ Goal deleted")

asyncio.run(test_goals())
