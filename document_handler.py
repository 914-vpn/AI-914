
import os
import re

from documents import (
    create_document,
    create_presentation,
)


def safe_filename(title):
    title = re.sub(r'[\\/:*?"<>|]', "", str(title or ""))
    title = title.strip().replace(" ", "_")
    return title[:60] or "AI_914_document"


def create_user_document(title, content, file_type="docx"):
    title = safe_filename(title)

    if file_type not in ("docx", "pdf", "txt"):
        return {
            "success": False,
            "error": "Неподдерживаемый формат документа.",
        }

    try:
        path = create_document(
            title,
            content,
            file_type,
        )

        return {
            "success": True,
            "path": path,
            "filename": os.path.basename(path),
        }

    except Exception:
        return {
            "success": False,
            "error": "Не удалось создать документ.",
        }


def create_user_presentation(title, slides):
    title = safe_filename(title)

    if not isinstance(slides, list) or not slides:
        return {
            "success": False,
            "error": "В презентации должен быть хотя бы один слайд.",
        }

    try:
        path = create_presentation(title, slides)

        return {
            "success": True,
            "path": path,
            "filename": os.path.basename(path),
        }

    except Exception:
        return {
            "success": False,
            "error": "Не удалось создать презентацию.",
        }
