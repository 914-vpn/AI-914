
MODELS = {
    "chatgpt": {
        "name": "ChatGPT",
        "provider": "openrouter",
        "model": "openai/gpt-oss-20b:free",
        "description": "Универсальный помощник",
        "vision": False,
        "enabled": True,
    },
    "claude": {
        "name": "Claude",
        "provider": "openrouter",
        "model": "anthropic/claude-3.5-haiku",
        "description": "Тексты и анализ",
        "vision": True,
        "enabled": False,
    },
    "gemini": {
        "name": "Gemini",
        "provider": "openrouter",
        "model": "google/gemini-2.0-flash-exp:free",
        "description": "Мультимодальный помощник",
        "vision": True,
        "enabled": True,
    },
    "deepseek": {
        "name": "DeepSeek",
        "provider": "openrouter",
        "model": "deepseek/deepseek-r1:free",
        "description": "Логика и программирование",
        "vision": False,
        "enabled": True,
    },
    "llama": {
        "name": "Llama",
        "provider": "openrouter",
        "model": "meta-llama/llama-3.3-70b-instruct:free",
        "description": "Открытая языковая модель",
        "vision": False,
        "enabled": True,
    },
}


def get_model(model_id):
    return MODELS.get(model_id)


def get_available_models():
    return {
        key: value
        for key, value in MODELS.items()
        if value["enabled"]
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
