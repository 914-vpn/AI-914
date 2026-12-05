
import base64

from ai import generate_response


HOMEWORK_MODES = {
    "solve": "Реши задание полностью и объясни каждый шаг.",
    "explain": "Объясни, как решать такое задание. Не ограничивайся ответом.",
    "check": "Проверь решение пользователя, найди ошибки и объясни исправления.",
}

SUBJECTS = [
    "Математика",
    "Алгебра",
    "Геометрия",
    "Русский язык",
    "Литература",
    "Английский язык",
    "История",
    "Биология",
    "География",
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

    instruction = HOMEWORK_MODES[mode]

    prompt = f"""
Ты — учебный помощник AI 914.

Предмет: {subject}

Задание:
{question or "Пользователь отправил фотографию задания."}

Инструкция:
{instruction}

Правила:
1. Отвечай на русском языке.
2. Объясняй простыми словами.
3. Показывай ход решения.
4. Не придумывай условия задания.
5. Если фотография нечёткая, попроси прислать её ещё раз.
6. В конце выдели итоговый ответ.
"""

    image_data = None

    if image_bytes:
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
