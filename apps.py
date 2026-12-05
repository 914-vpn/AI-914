
import aiohttp
from urllib.parse import quote


PLAY_STORE_URL = (
    "https://play.google.com/store/search?q={}&c=apps"
)

APP_STORE_URL = (
    "https://apps.apple.com/search?term={}"
)


async def search_android_apps(query):
    return {
        "platform": "Android",
        "query": query,
        "url": PLAY_STORE_URL.format(quote(query)),
    }


async def search_iphone_apps(query):
    return {
        "platform": "iPhone",
        "query": query,
        "url": APP_STORE_URL.format(quote(query)),
    }


async def search_apps(query, platform="all"):
    results = []

    if platform in ("all", "android"):
        results.append(await search_android_apps(query))

    if platform in ("all", "iphone"):
        results.append(await search_iphone_apps(query))

    return results


async def find_games_by_description(
    description,
    model_id="gemini",
):
    from ai import generate_response

    prompt = f"""
Пользователь ищет игру по описанию.

Описание пользователя:
{description}

Подбери 5 наиболее подходящих игр.

Для каждой игры укажи:
1. Название.
2. Жанр.
3. Краткое описание.
4. Почему она подходит под запрос.
5. На каких платформах доступна, если известно.

Не выдумывай игры и не утверждай, что игра доступна
на платформе, если не уверен.

Если точных совпадений нет, предложи похожие варианты.
Ответ оформи красиво и понятно.
"""

    messages = [
        {
            "role": "user",
            "content": prompt,
        }
    ]

    return await generate_response(
        messages=messages,
        model_id=model_id,
    )


async def smart_game_search(
    query,
    platform="all",
    model_id="gemini",
):
    recommendations = await find_games_by_description(
        query,
        model_id,
    )

    search_links = await search_apps(query, platform)

    return {
        "recommendations": recommendations,
        "search_links": search_links,
    }


def format_app_results(results):
    text = "🎮 AI 914 — ПОИСК ИГР\n\n"

    text += results["recommendations"]
    text += "\n\n🔗 ПОИСК В МАГАЗИНАХ:\n\n"

    for item in results["search_links"]:
        text += (
            f"📱 {item['platform']}\n"
            f"{item['url']}\n\n"
        )

    return text
