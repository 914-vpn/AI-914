
import aiohttp
from urllib.parse import quote

from config import REQUEST_TIMEOUT


async def web_search(query, limit=5):
    if not query or not query.strip():
        return []

    url = (
        "https://api.duckduckgo.com/"
        f"?q={quote(query.strip())}"
        "&format=json"
        "&no_html=1"
        "&skip_disambig=1"
    )

    timeout = aiohttp.ClientTimeout(
        total=REQUEST_TIMEOUT
    )

    try:
        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return []

                data = await response.json(
                    content_type=None
                )

        results = []

        abstract = data.get("AbstractText")
        abstract_url = data.get("AbstractURL")

        if abstract:
            results.append({
                "title": data.get("Heading", "Результат"),
                "description": abstract,
                "url": abstract_url or "",
            })

        def collect_topics(topics):
            for topic in topics:
                if len(results) >= limit:
                    return

                if "Topics" in topic:
                    collect_topics(topic["Topics"])
                    continue

                text = topic.get("Text")
                url = topic.get("FirstURL")

                if text and url:
                    results.append({
                        "title": text.split(" - ")[0],
                        "description": text,
                        "url": url,
                    })

        collect_topics(data.get("RelatedTopics", []))

        return results[:limit]

    except (
        aiohttp.ClientError,
        ValueError,
        TypeError,
    ):
        return []


def format_search_results(results):
    if not results:
        return (
            "🔎 Не удалось найти результаты.\n"
            "Попробуй изменить запрос."
        )

    text = "🔎 РЕЗУЛЬТАТЫ ПОИСКА\n\n"

    for index, item in enumerate(results, start=1):
        text += (
            f"{index}. {item['title']}\n"
            f"{item['description']}\n"
        )

        if item.get("url"):
            text += f"🔗 {item['url']}\n"

        text += "\n"

    return text
