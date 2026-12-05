
import aiohttp

from config import (
    OPENROUTER_API_KEY,
    OPENROUTER_API_URL,
    REQUEST_TIMEOUT,
)
from models import get_model


SYSTEM_PROMPT = """
Ты — AI 914, универсальный ИИ-помощник.

Твой девиз: ALL AI. ONE PLACE.

Правила:
- Отвечай понятно и полезно.
- Используй язык пользователя.
- Объясняй сложные темы простыми словами.
- Помогай с программированием.
- В школьных заданиях показывай решение по шагам.
- Не придумывай факты, если не знаешь ответ.
- Сохраняй дружелюбный и уважительный тон.
"""


async def generate_response(
    messages,
    model_id="chatgpt",
    image_base64=None,
):
    if not OPENROUTER_API_KEY:
        return "ИИ пока не подключён. Не настроен API-ключ."

    model_info = get_model(model_id)

    if not model_info:
        return "Выбранная модель не найдена."

    if not model_info["enabled"]:
        return "Эта модель пока не подключена."

    if image_base64 and not model_info.get("vision", False):
        return "Выбранная модель не поддерживает анализ изображений."

    conversation = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    conversation.extend(messages)

    if image_base64 and conversation:
        last_message = conversation[-1]

        if last_message["role"] == "user":
            text = last_message["content"]

            last_message["content"] = [
                {
                    "type": "text",
                    "text": text,
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": (
                            "data:image/jpeg;base64,"
                            + image_base64
                        )
                    },
                },
            ]

    payload = {
        "model": model_info["model"],
        "messages": conversation,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                OPENROUTER_API_URL,
                json=payload,
                headers=headers,
            ) as response:

                data = await response.json()

                if response.status != 200:
                    error = data.get("error", {}).get(
                        "message",
                        "Неизвестная ошибка API",
                    )
                    return f"Ошибка подключения к ИИ: {error}"

                choices = data.get("choices", [])

                if not choices:
                    return "Модель не вернула ответ."

                answer = choices[0]["message"]["content"]

                if isinstance(answer, list):
                    answer = "\n".join(
                        item.get("text", "")
                        for item in answer
                        if item.get("type") == "text"
                    )

                return answer or "Пустой ответ от модели."

    except aiohttp.ClientError:
        return "Не удалось подключиться к серверу ИИ."

    except TimeoutError:
        return "Время ожидания ответа истекло."

    except Exception as error:
        return f"Произошла ошибка: {error}"
