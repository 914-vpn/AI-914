
MODELS = {
    "chatgpt": {
        "name": "GPT",
        "provider": "OpenAI",
        "model": "openai/gpt-oss-20b:free",
        "enabled": True,
        "vision": False,
    },
    "claude": {
        "name": "Claude",
        "provider": "Anthropic",
        "model": "anthropic/claude-3.5-haiku",
        "enabled": False,
        "vision": True,
    },
    "gemini": {
        "name": "Gemini",
        "provider": "Google",
        "model": "google/gemini-2.0-flash-exp:free",
        "enabled": True,
        "vision": True,
    },
    "deepseek": {
        "name": "DeepSeek",
        "provider": "DeepSeek",
        "model": "deepseek/deepseek-r1:free",
        "enabled": True,
        "vision": False,
    },
    "llama": {
        "name": "Llama",
        "provider": "Meta",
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
