
from database import (
    save_memory,
    get_memories,
    clear_memories,
    save_message,
    get_history,
    clear_history,
)


async def remember(user_id, information):
    information = information.strip()

    if not information:
        return False

    await save_memory(user_id, information)
    return True


async def recall(user_id):
    memories = await get_memories(user_id)

    if not memories:
        return "Пока ничего не сохранено."

    return "\n".join(
        f"• {memory}"
        for memory in memories
    )


async def forget_all(user_id):
    await clear_memories(user_id)
    return "Сохранённая память очищена."


async def add_to_history(user_id, role, content):
    await save_message(user_id, role, content)


async def get_user_history(user_id, limit=20):
    return await get_history(user_id, limit)


async def reset_history(user_id):
    await clear_history(user_id)
    return "История переписки очищена."


async def build_context(user_id, limit=20):
    history = await get_history(user_id, limit)
    memories = await get_memories(user_id)

    context = []

    if memories:
        memory_text = "\n".join(memories)

        context.append({
            "role": "system",
            "content": (
                "Полезная информация, сохранённая о пользователе:\n"
                + memory_text
            ),
        })

    for role, content in history:
        if role in ("user", "assistant"):
            context.append({
                "role": role,
                "content": content,
            })

    return context
