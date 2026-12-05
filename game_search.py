
import json
from ai import generate_response


async def find_similar_games(
    description,
    model_id="gemini",
    limit=5,
):
    if not description or not description.strip():
        return []

    prompt = f"""
Ты — эксперт по видеоиграм и мобильным приложениям.

Пользователь ищет игру или приложение по описанию:

{description.strip()}

Подбери до {limit} реально существующих игр,
которые максимально соответствуют описанию.

Если точную игру определить невозможно,
предложи несколько наиболее похожих вариантов.

Верни только корректный JSON без Markdown и пояснений:

{{
  "games": [
    {{
      "name": "Название",
      "genre": "Жанр",
      "description": "Краткое описание",
      "similarity": "Почему подходит"
    }}
  ]
}}

Не придумывай несуществующие игры.
Не добавляй вымышленные ссылки и названия.
"""

    answer = await generate_response(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model_id=model_id,
    )

    if not answer or answer.startswith("Ошибка"):
        return []

    try:
        cleaned = answer.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.rsplit("```", 1)[0]

        data = json.loads(cleaned)
        games = data.get("games", [])

        if not isinstance(games, list):
            return []

        results = []

        for game in games[:limit]:
            if not isinstance(game, dict):
                continue

            name = game.get("name", "")

            if not isinstance(name, str) or not name.strip():
                continue

            results.append({
                "name": name.strip(),
                "genre": str(
                    game.get("genre", "Не указан")
                ),
                "description": str(
                    game.get("description", "")
                ),
                "similarity": str(
                    game.get("similarity", "")
                ),
            })

        return results

    except (ValueError, TypeError, AttributeError):
        return []


def format_game_results(games):
    if not games:
        return "Не удалось найти подходящие игры."

    result = "🎮 Найденные игры:\n\n"

    for index, game in enumerate(games, start=1):
        result += (
            f"{index}. {game['name']}\n"
            f"Жанр: {game['genre']}\n"
            f"{game['description']}\n\n"
        )

    return result

