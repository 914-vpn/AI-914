
from database import get_user, set_model
from models import (
    get_available_models,
    get_model_name,
)


async def get_user_settings(user_id):
    user = await get_user(user_id)

    if not user:
        return {
            "model": "chatgpt",
            "model_name": "ChatGPT",
        }

    model_id = user[3]

    return {
        "model": model_id,
        "model_name": get_model_name(model_id),
    }


async def change_user_model(user_id, model_id):
    models = get_available_models()

    if model_id not in models:
        return False

    await set_model(user_id, model_id)
    return True


def get_settings_menu_text(settings):
    return (
        "⚙️ НАСТРОЙКИ AI 914\n\n"
        f"🤖 Текущая модель: {settings['model_name']}\n\n"
        "Изменить модель можно командой /models\n"
        "Очистить историю: /clear\n"
        "Очистить память: /forget"
    )
