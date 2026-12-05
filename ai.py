import aiohttp
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL

URL = "https://openrouter.ai/api/v1/chat/completions"

class FreeModelLimit(Exception):
    pass

async def ask(messages, model=None):
    if not OPENROUTER_API_KEY:
        return ("Для ИИ-чата нужен бесплатный ключ OpenRouter. "
                "Добавь OPENROUTER_API_KEY в секреты GitHub. Покупать кредиты не нужно.")
    payload = {
        "model": model or OPENROUTER_MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1200
    }
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/914-vpn/AI-914",
        "X-Title": "AI 914"
    }
    timeout = aiohttp.ClientTimeout(total=90)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(URL, json=payload, headers=headers) as resp:
            data = await resp.json(content_type=None)
            if resp.status == 429:
                raise FreeModelLimit("Бесплатный лимит временно исчерпан. Попробуй позже.")
            if resp.status in (401, 403):
                return "OpenRouter не принял ключ. Проверь OPENROUTER_API_KEY в Secrets."
            if resp.status >= 400:
                err = data.get("error", {}).get("message", "неизвестная ошибка")
                return f"Бесплатная модель сейчас недоступна: {err[:250]}"
            try:
                return data["choices"][0]["message"]["content"].strip()
            except (KeyError, IndexError, TypeError):
                return "Модель вернула пустой или неподдерживаемый ответ. Попробуй ещё раз."
