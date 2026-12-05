
import base64

from ai import generate_response


HOMEWORK_MODES = {
    "solve": {
        "name": "Решить с объяснением",
        "prompt": (
            "Реши задание полностью. Покажи ход решения, "
            "объясни каждый шаг и выдели ответ."
        ),
    },
    "explain": {
        "name": "Объяснить решение",
        "prompt": (
            "Не просто дай ответ. Научи пользователя решать "
            "такой тип заданий самостоятельно. Объясняй постепенно."
        ),
    },
    "check": {
        "name": "Проверить мой ответ",
        "prompt": (
            "Проверь решение пользователя. Найди ошибки, "
            "объясни их и покажи правильный вариант."
        ),
    },
}


SUBJECTS = [
    "Математика",
    "Алгебра",
    "Геометрия",
    "Физика",
    "Химия",
    "Биология",
    "Русский язык",
    "Английский язык",
    "История",
    "География",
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

    mode_info = HOMEWORK_MODES[mode]

    prompt = f"""
Предмет: {subject}

Режим: {mode_info['name']}

Инструкция:
{mode_info['prompt']}

Задание или вопрос:
{question}

Если условие на фотографии плохо видно, попроси пользователя
прислать более чёткое изображение. Не выдумывай отсутствующие
условия. Если данных недостаточно, задай уточняющий вопрос.
"""

    messages = [
        {
            "role": "user",
            "content": prompt,
        }
    ]

    image_base64 = None

    if image_bytes:
        image_base64 = base64.b64encode(
            image_bytes
        ).decode("utf-8")

    return await generate_response(
        messages=messages,
        model_id=model_id,
        image_base64=image_base64,
    )


def get_homework_modes():
    return HOMEWORK_MODES


def get_subjects():
    return SUBJECTS
