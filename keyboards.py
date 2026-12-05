from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🤖 ИИ-чат"), KeyboardButton(text="📚 Помощь с ДЗ")],
            [KeyboardButton(text="📄 Создать TXT"), KeyboardButton(text="🧹 Очистить историю")],
            [KeyboardButton(text="ℹ️ Помощь"), KeyboardButton(text="📊 Лимиты")]
        ], resize_keyboard=True
    )
