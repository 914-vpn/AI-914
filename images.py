
import aiohttp

from config import (
    IMAGE_API_KEY,
    IMAGE_API_URL,
    REQUEST_TIMEOUT,
)


async def generate_image(prompt, width=1024, height=1024):
    if not IMAGE_API_KEY or not IMAGE_API_URL:
        return {
            "success": False,
            "error": (
                "Генерация изображений пока не настроена. "
                "Необходимо подключить сервис генерации."
            ),
        }

    if not prompt or not prompt.strip():
        return {
            "success": False,
            "error": "Напиши описание изображения.",
        }

    if not (256 <= width <= 2048):
        return {
            "success": False,
            "error": "Недопустимая ширина изображения.",
        }

    if not (256 <= height <= 2048):
        return {
            "success": False,
            "error": "Недопустимая высота изображения.",
        }

    payload = {
        "prompt": prompt.strip(),
        "width": width,
        "height": height,
    }

    headers = {
        "Authorization": f"Bearer {IMAGE_API_KEY}",
        "Content-Type": "application/json",
    }

    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)

    try:
        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:
            async with session.post(
                IMAGE_API_URL,
                headers=headers,
                json=payload,
            ) as response:

                if response.status not in (200, 201):
                    return {
                        "success": False,
                        "error": (
                            "Сервис генерации вернул ошибку: "
                            f"{response.status}"
                        ),
                    }

                data = await response.json()

                image_url = (
                    data.get("url")
                    or data.get("image_url")
                )

                if not image_url and data.get("data"):
                    first = data["data"][0]

                    if isinstance(first, dict):
                        image_url = first.get("url")

                if not image_url:
                    return {
                        "success": False,
                        "error": "Сервис не вернул изображение.",
                    }

                if not image_url.startswith(
                    ("https://", "http://")
                ):
                    return {
                        "success": False,
                        "error": "Сервис вернул неправильную ссылку.",
                    }

                return {
                    "success": True,
                    "url": image_url,
                }

    except aiohttp.ClientError:
        return {
            "success": False,
            "error": "Не удалось подключиться к сервису изображений.",
        }

    except (ValueError, TypeError, KeyError):
        return {
            "success": False,
            "error": "Сервис вернул неправильный ответ.",
        }
