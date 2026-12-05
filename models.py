
MODELS = {
    "chatgpt": {
        "name": "GPT (OpenRouter)",
        "model": "openai/gpt-oss-20b:free",
        "enabled": True,
        "vision": False,
    },
    "claude": {
        "name": "Claude",
        "model": "anthropic/claude-3.5-haiku",
        "enabled": False,
        "vision": True,
    },
    "gemini": {
        "name": "Gemini",
        "model": "google/gemini-2.0-flash-exp:free",
        "enabled": True,
        "vision": True,
    },
    "deepseek": {
        "name": "DeepSeek",
        "model": "deepseek/deepseek-r1:free",
        "enabled": True,
        "vision": False,
    },
    "llama": {
        "name": "Llama",
        "model": "meta-llama/llama-3.3-70b-instruct:free",
        "enabled": True,
        "vision": False,
    },
}


def get_model(model_id):
    return MODELS.get(model_id)


def get_available_models():
    return {
        model_id: data
        for model_id, data in MODELS.items()
        if data["enabled"]
    }


def get_model_name(model_id):
    model = get_model(model_id)

    if model:
        return model["name"]

    return "Неизвестная модель"


def get_model_ids():
    return list(MODELS.keys())


def is_model_enabled(model_id):
    model = get_model(model_id)

    return bool(model and model["enabled"])
