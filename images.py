
import os
import aiohttp


IMAGE_API_KEY = os.getenv("IMAGE_API_KEY", "")

IMAGE_API_URL = os.getenv(
    "IMAGE_API_URL",
    ""
)


async def generate_image(prompt, width=1024, height=1024):
    if not IMAGE_API_KEY or not IMAGE_API_URL:
        return {
            "success": False,
            "error": (
                "Генерация изображений пока не подключена. "
                "Нужно настроить бесплатный или доступный API."
            ),
        }

    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
    }

    headers = {
        "Authorization": f"Bearer {IMAGE_API_KEY}",
        "Content-Type": "application/json",
    }

    timeout = aiohttp.ClientTimeout(total=120)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                IMAGE_API_URL,
                json=payload,
                headers=headers,
            ) as response:

                if response.status not in (200, 201):
                    return {
                        "success": False,
                        "error": f"Ошибка сервиса: {response.status}",
                    }

                data = await response.json()

                image_url = (
                    data.get("image_url")
                    or data.get("url")
                )

                if not image_url:
                    return {
                        "success": False,
                        "error": "Сервис не вернул ссылку на изображение.",
                    }

                return {
                    "success": True,
                    "url": image_url,
                }

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
        }
