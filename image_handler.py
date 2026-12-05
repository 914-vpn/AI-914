
import aiohttp

from images import generate_image


async def create_user_image(prompt):
    if not prompt or not prompt.strip():
        return {
            "success": False,
            "error": "Опиши изображение, которое хочешь создать.",
        }

    result = await generate_image(prompt.strip())

    if not result.get("success"):
        return result

    return {
        "success": True,
        "url": result["url"],
        "prompt": prompt,
    }


async def download_image(url):
    timeout = aiohttp.ClientTimeout(total=60)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return None

                content_type = response.headers.get(
                    "Content-Type",
                    "",
                )

                if not content_type.startswith("image/"):
                    return None

                return await response.read()

    except Exception:
        return None
