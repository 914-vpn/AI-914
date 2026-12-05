
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


def main_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🤖 ИИ-чат",
                    callback_data="menu_chat",
                ),
                InlineKeyboardButton(
                    text="📚 Домашка",
                    callback_data="menu_homework",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🎨 Генерация изображений",
                    callback_data="menu_images",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📄 Документы и презентации",
                    callback_data="menu_documents",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔎 Поиск игр и приложений",
                    callback_data="menu_apps",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🧠 Моя память",
                    callback_data="menu_memory",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="⚙️ Настройки",
                    callback_data="menu_settings",
                ),
            ],
        ]
    )


def model_menu(models):
    buttons = []

    for model_id, model in models.items():
        buttons.append([
            InlineKeyboardButton(
                text=model["name"],
                callback_data=f"model_{model_id}",
            )
        ])

    return InlineKeyboardMarkup(
        inline_keyboard=buttons
    )


def homework_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Решить с объяснением",
                    callback_data="hw_solve",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📖 Объяснить решение",
                    callback_data="hw_explain",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔍 Проверить мой ответ",
                    callback_data="hw_check",
                )
            ],
        ]
    )


def platform_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📱 Android",
                    callback_data="platform_android",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🍎 iPhone",
                    callback_data="platform_iphone",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🌍 Обе платформы",
                    callback_data="platform_all",
                )
            ],
        ]
    )
