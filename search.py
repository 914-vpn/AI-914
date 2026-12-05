
import aiohttp
from urllib.parse import quote

from config import REQUEST_TIMEOUT


async def web_search(query, limit=5):
    """
    Поиск информации в интернете через DuckDuckGo.
    Возвращает найденные ссылки и краткие описания.
    """

    url = (
        "https://api.duckduckgo.com/"
        f"?q={quote(query)}"
        "&format=json"
        "&no_html=1"
        "&skip_disambig=1"
    )

    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return []

                data = await response.json()

        results = []

        abstract = data.get("AbstractText")

        if abstract:
            results.append({
                "title": data.get("Heading", "Результат"),
                "description": abstract,
                "url": data.get("AbstractURL", ""),
            })

        def collect(items):
            for item in items:
                if len(results) >= limit:
                    return

                if item.get("Text") and item.get("FirstURL"):
                    results.append({
                        "title": item["Text"][:100],
                        "description": item["Text"],
                        "url": item["FirstURL"],
                    })

                collect(item.get("Topics", []))

        collect(data.get("RelatedTopics", []))

        return results[:limit]

    except Exception:
        return []


def format_search_results(results):
    if not results:
        return "Ничего не найдено. Попробуй изменить запрос."

    text = "🔎 Результаты поиска:\n\n"

    for index, result in enumerate(results, start=1):
        text += (
            f"{index}. {result['title']}\n"
            f"{result['description']}\n"
            f"{result['url']}\n\n"
        )

    return text
