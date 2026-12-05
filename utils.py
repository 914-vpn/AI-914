
import os
import re


def split_text(text, limit=4000):
    """Разбивает длинный текст на части для Telegram."""
    if not text:
        return []

    parts = []

    while len(text) > limit:
        split_at = text.rfind("\n", 0, limit)

        if split_at == -1:
            split_at = text.rfind(" ", 0, limit)

        if split_at == -1:
            split_at = limit

        parts.append(text[:split_at].strip())
        text = text[split_at:].strip()

    if text:
        parts.append(text)

    return parts


def safe_filename(name, default="AI_914_file"):
    name = re.sub(
        r'[\\/:*?"<>|]',
        "",
        str(name),
    )
    name = re.sub(r"\s+", "_", name.strip())
    name = name[:60]

    return name or default


def get_file_extension(filename):
    return os.path.splitext(filename)[1].lower()


def is_allowed_file(filename, allowed_extensions):
    extension = get_file_extension(filename)
    return extension in allowed_extensions
