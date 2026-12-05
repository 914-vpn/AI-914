
from database import get_user, save_user, set_model
from models import (
    get_available_models,
    is_model_enabled,
)


async def get_user_settings(user_id):
    user = await get_user(user_id)

    if not user:
        await save_user(user_id)
        user = await get_user(user_id)

    selected_model = user[3] if user else "chatgpt"

    if not is_model_enabled(selected_model):
        selected_model = "chatgpt"

    return {
        "model": selected_model,
    }


async def change_user_model(user_id, model_id):
    if not is_model_enabled(model_id):
        return {
            "success": False,
            "error": "Эта модель недоступна.",
        }

    await save_user(user_id)
    await set_model(user_id, model_id)

    return {
        "success": True,
        "model": model_id,
    }


def get_model_options():
    return get_available_models()
