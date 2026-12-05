
import re
import os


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
    """Удаляет запрещённые символы из имени файла."""
    name = re.sub(r'[\\/:*?"<>|]', "", str(name))
    name = re.sub(r"\s+", "_", name.strip())
    name = name[:60]

    return name or default


def get_file_extension(filename):
    """Возвращает расширение файла."""
    return os.path.splitext(filename)[1].lower()


def is_allowed_file(filename, allowed_extensions):
    """Проверяет допустимое расширение файла."""
    extension = get_file_extension(filename)

    return extension in allowed_extensions
