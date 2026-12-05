
from urllib.parse import quote

from game_search import find_similar_games


async def smart_game_search(
    query,
    platform="all",
    model_id="gemini",
):
    if not query or not query.strip():
        return []

    games = await find_similar_games(
        description=query.strip(),
        model_id=model_id,
        limit=5,
    )

    results = []

    for game in games:
        name = game.get("name", "").strip()

        if not name:
            continue

        item = {
            "name": name,
            "genre": game.get("genre", "Не указан"),
            "description": game.get("description", ""),
            "similarity": game.get("similarity", ""),
        }

        if platform in ("all", "android"):
            item["android_url"] = (
                "https://play.google.com/store/search?q="
                + quote(name)
                + "&c=apps"
            )

        if platform in ("all", "iphone"):
            item["iphone_url"] = (
                "https://apps.apple.com/search?term="
                + quote(name)
            )

        results.append(item)

    return results


def format_app_results(games):
    if not games:
        return (
            "🎮 Не удалось найти подходящие игры.\n\n"
            "Попробуй описать игру подробнее."
        )

    result = "👑 AI 914 — ПОИСК ИГР И ПРИЛОЖЕНИЙ\n\n"

    for index, game in enumerate(games, start=1):
        result += (
            f"{index}. {game['name']}\n"
            f"🎯 Жанр: {game.get('genre', 'Не указан')}\n"
            f"📝 {game.get('description', '')}\n"
            f"💡 Почему подходит: "
            f"{game.get('similarity', '')}\n"
        )

        if game.get("android_url"):
            result += (
                f"🤖 Android: {game['android_url']}\n"
            )

        if game.get("iphone_url"):
            result += (
                f"🍎 iPhone: {game['iphone_url']}\n"
            )

        result += "\n"

    result += (
        "ℹ️ Ссылки ведут на поиск в магазинах. "
        "Проверь доступность приложения в своём регионе."
    )

    return result
