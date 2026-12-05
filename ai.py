
import aiohttp

from config import (
    OPENROUTER_API_KEY,
    OPENROUTER_API_URL,
    REQUEST_TIMEOUT,
)
from models import get_model


SYSTEM_PROMPT = """
Ты — AI 914, универсальный ИИ-помощник.
Твой слоган: ALL AI. ONE PLACE.

Отвечай понятно, полезно и дружелюбно.
Используй язык пользователя.
Если не знаешь ответ, честно скажи об этом.
Не выдумывай факты.
"""


async def generate_response(
    messages,
    model_id="chatgpt",
    image_base64=None,
):
    if not OPENROUTER_API_KEY:
        return "Ошибка: API-ключ OpenRouter не настроен."

    model_data = get_model(model_id)

    if not model_data or not model_data.get("enabled"):
        return "Выбранная модель недоступна."

    model_name = model_data["model"]

    prepared_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    for message in messages:
        prepared_messages.append(message.copy())

    if image_base64:
        if not model_data.get("vision"):
            return "Эта модель не поддерживает анализ изображений."

        if not prepared_messages:
            return "Не удалось подготовить изображение."

        last_message = prepared_messages[-1]

        if last_message["role"] != "user":
            return "Изображение должно быть частью сообщения пользователя."

        last_message["content"] = [
            {
                "type": "text",
                "text": last_message.get("content", ""),
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": image_base64
                },
            },
        ]

    payload = {
        "model": model_name,
        "messages": prepared_messages,
        "temperature": 0.7,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/914-vpn/AI-914",
        "X-Title": "AI 914",
    }

    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                OPENROUTER_API_URL,
                headers=headers,
                json=payload,
            ) as response:

                if response.status != 200:
                    error_text = await response.text()
                    return (
                        f"Ошибка ИИ (код {response.status}).\n"
                        f"{error_text[:500]}"
                    )

                data = await response.json()

                choices = data.get("choices", [])

                if not choices:
                    return "ИИ не вернул ответ. Попробуй ещё раз."

                content = choices[0]["message"].get("content", "")

                if isinstance(content, list):
                    content = "\n".join(
                        item.get("text", "")
                        for item in content
                        if isinstance(item, dict)
                    )

                return content or "ИИ вернул пустой ответ."

    except aiohttp.ClientError:
        return "Не удалось подключиться к серверу ИИ."

    except TimeoutError:
        return "Сервер ИИ слишком долго отвечает. Попробуй ещё раз."

    except (KeyError, ValueError, TypeError):
        return "Получен неправильный ответ от сервера ИИ."
