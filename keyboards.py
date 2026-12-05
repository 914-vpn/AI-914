
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


def main_menu():
    keyboard = [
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
                text="🎨 Изображения",
                callback_data="menu_images",
            ),
            InlineKeyboardButton(
                text="📄 Документы",
                callback_data="menu_documents",
            ),
        ],
        [
            InlineKeyboardButton(
                text="🎮 Игры и приложения",
                callback_data="menu_apps",
            ),
        ],
        [
            InlineKeyboardButton(
                text="🧠 Память",
                callback_data="menu_memory",
            ),
            InlineKeyboardButton(
                text="⚙️ Настройки",
                callback_data="menu_settings",
            ),
        ],
    ]

    return InlineKeyboardMarkup(
        inline_keyboard=keyboard
    )


def model_menu(models):
    keyboard = []

    for model_id, data in models.items():
        keyboard.append([
            InlineKeyboardButton(
                text=f"🤖 {data['name']}",
                callback_data=f"model_{model_id}",
            )
        ])

    return InlineKeyboardMarkup(
        inline_keyboard=keyboard
    )


def homework_menu():
    keyboard = [
        [
            InlineKeyboardButton(
                text="✍️ Решить и объяснить",
                callback_data="hw_solve",
            )
        ],
        [
            InlineKeyboardButton(
                text="📖 Объяснить способ",
                callback_data="hw_explain",
            )
        ],
        [
            InlineKeyboardButton(
                text="✅ Проверить ответ",
                callback_data="hw_check",
            )
        ],
    ]

    return InlineKeyboardMarkup(
        inline_keyboard=keyboard
    )


def platform_menu():
    keyboard = [
        [
            InlineKeyboardButton(
                text="🤖 Android",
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
                text="🌐 Все платформы",
                callback_data="platform_all",
            )
        ],
    ]

    return InlineKeyboardMarkup(
        inline_keyboard=keyboard
    )
