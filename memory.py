
from database import (
    save_message,
    get_history,
    clear_history,
    save_memory,
    get_memories,
    clear_memories,
)


async def remember(user_id, text):
    if not text or not text.strip():
        return False

    await save_memory(user_id, text.strip())
    return True


async def recall(user_id):
    return await get_memories(user_id)


async def forget(user_id):
    await clear_memories(user_id)
    return True


async def save_chat_message(user_id, role, content):
    if not content:
        return False

    await save_message(user_id, role, content)
    return True


async def get_chat_history(user_id, limit=20):
    return await get_history(user_id, limit)


async def clear_chat_history(user_id):
    await clear_history(user_id)
    return True


async def build_context(user_id, limit=20):
    memories = await recall(user_id)
    history = await get_chat_history(user_id, limit)

    context = []

    if memories:
        memory_text = "\n".join(
            f"- {item}" for item in memories
        )

        context.append({
            "role": "system",
            "content": (
                "Полезная информация из памяти пользователя:\n"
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
