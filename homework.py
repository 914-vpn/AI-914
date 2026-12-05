
import base64

from ai import generate_response
from models import get_available_models


HOMEWORK_MODES = {
    "solve": "Реши задание полностью и объясни каждый шаг.",
    "explain": "Объясни способ решения, не выдавая только готовый ответ.",
    "check": "Проверь решение пользователя, найди ошибки и объясни исправления.",
}

SUBJECTS = [
    "Математика",
    "Алгебра",
    "Геометрия",
    "Русский язык",
    "Английский язык",
    "История",
    "Биология",
    "Физика",
    "Химия",
    "Информатика",
    "Другой предмет",
]


async def process_homework(
    question,
    image_bytes=None,
    mode="solve",
    subject="Другой предмет",
    model_id="gemini",
):
    if mode not in HOMEWORK_MODES:
        mode = "solve"

    prompt = (
        f"Предмет: {subject}\n"
        f"Режим: {HOMEWORK_MODES[mode]}\n\n"
        f"Задание:\n{question}\n\n"
        "Объясняй понятным языком, последовательно и без "
        "пропуска важных шагов. Если данных недостаточно, "
        "скажи об этом. Не выдумывай условие задания."
    )

    image_data = None

    if image_bytes:
        if len(image_bytes) > 10 * 1024 * 1024:
            return "Фотография слишком большая. Максимум — 10 МБ."

        available = get_available_models()

        if not available.get(model_id, {}).get("vision"):
            model_id = next(
                (
                    key
                    for key, value in available.items()
                    if value.get("vision")
                ),
                None,
            )

        if not model_id:
            return "Сейчас нет доступной модели для анализа фотографий."

        encoded = base64.b64encode(image_bytes).decode("utf-8")
        image_data = f"data:image/jpeg;base64,{encoded}"

    messages = [
        {
            "role": "user",
            "content": prompt,
        }
    ]

    return await generate_response(
        messages=messages,
        model_id=model_id,
        image_base64=image_data,
    )


def get_homework_modes():
    return HOMEWORK_MODES


def get_subjects():
    return SUBJECTS

