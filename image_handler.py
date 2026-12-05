
import aiohttp

from images import generate_image
from config import REQUEST_TIMEOUT, MAX_IMAGE_SIZE_MB


async def create_user_image(prompt):
    if not prompt or not prompt.strip():
        return {
            "success": False,
            "error": "Опиши изображение, которое хочешь создать.",
        }

    return await generate_image(prompt.strip())


async def download_image(url):
    if not url or not url.startswith("https://"):
        return None

    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)

    try:
        async with aiohttp.ClientSession(
            timeout=timeout
        ) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return None

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if not content_type.startswith("image/"):
                    return None

                max_size = MAX_IMAGE_SIZE_MB * 1024 * 1024
                content_length = response.headers.get(
                    "Content-Length"
                )

                if content_length:
                    if int(content_length) > max_size:
                        return None

                image_bytes = await response.read()

                if len(image_bytes) > max_size:
                    return None

                return image_bytes

    except (aiohttp.ClientError, ValueError):
        return None
