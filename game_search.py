
import json
from urllib.parse import quote

from ai import generate_response


async def find_similar_games(description, model_id="gemini", limit=5):
    prompt = f"""
Пользователь описывает игру, которую хочет найти:

{description}

Подбери {limit} игр, максимально похожих на описание.

Верни результат строго в формате JSON:
{{
    "games": [
        {{
            "name": "Название игры",
            "genre": "Жанр",
            "description": "Краткое описание",
            "similarity": "Почему подходит"
        }}
    ]
}}

Правила:
- Используй реальные существующие игры.
- Не придумывай названия.
- Предлагай разные варианты.
- Если точного совпадения нет, предложи похожие игры.
- Не утверждай, что игра доступна на конкретной платформе,
  если это неизвестно.
- Верни только JSON без Markdown.
"""

    messages = [
        {
            "role": "user",
            "content": prompt,
        }
    ]

    answer = await generate_response(
        messages=messages,
        model_id=model_id,
    )

    try:
        cleaned = answer.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.rsplit("```", 1)[0]

        data = json.loads(cleaned)
        games = data.get("games", [])

        results = []

        for game in games[:limit]:
            name = game.get("name", "").strip()

            if not name:
                continue

            results.append({
                "name": name,
                "genre": game.get("genre", "Не указан"),
                "description": game.get("description", ""),
                "similarity": game.get("similarity", ""),
                "android_url": (
                    "https://play.google.com/store/search?q="
                    + quote(name)
                    + "&c=apps"
                ),
                "iphone_url": (
                    "https://apps.apple.com/search?term="
                    + quote(name)
                ),
            })

        return results

    except (ValueError, TypeError, AttributeError):
        return []


def format_game_results(games):
    if not games:
        return (
            "Не удалось сформировать список игр. "
            "Попробуй описать игру подробнее."
        )

    text = "🎮 AI 914 — ПОХОЖИЕ ИГРЫ\n\n"

    for index, game in enumerate(games, start=1):
        text += (
            f"{index}. {game['name']}\n"
            f"🎯 Жанр: {game['genre']}\n"
            f"📝 {game['description']}\n"
            f"💡 Почему подходит: {game['similarity']}\n"
            f"📱 Android: {game['android_url']}\n"
            f"🍎 iPhone: {game['iphone_url']}\n\n"
        )

    text += (
        "Примечание: ссылки ведут на поиск в магазинах. "
        "Проверь совместимость и доступность игры в своём регионе."
    )

    return text
