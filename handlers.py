
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery

from keyboards import (
    main_menu,
    model_menu,
    homework_menu,
    platform_menu,
)

from models import get_available_models
from database import save_user, set_model, get_user
from memory import (
    remember,
    recall,
    forget_all,
    build_context,
    add_to_history,
)

from ai import generate_response
from homework import process_homework
from apps import smart_game_search, format_app_results
from search import web_search, format_search_results

router = Router()

user_modes = {}
user_platforms = {}


@router.message(CommandStart())
async def start_handler(message: Message):
    await save_user(
        message.from_user.id,
        message.from_user.username,
        message.from_user.first_name,
    )

    await message.answer(
        "👑 Добро пожаловать в AI 914!\n\n"
        "ALL AI. ONE PLACE.\n\n"
        "Твой универсальный ИИ-помощник.",
        reply_markup=main_menu(),
    )


@router.message(Command("help"))
async def help_handler(message: Message):
    await message.answer(
        "Команды AI 914:\n\n"
        "/start — главное меню\n"
        "/models — выбор модели\n"
        "/memory — моя память\n"
        "/forget — очистить память\n"
        "/clear — очистить историю\n"
        "/help — помощь"
    )


@router.message(Command("models"))
async def models_handler(message: Message):
    await message.answer(
        "Выбери модель:",
        reply_markup=model_menu(get_available_models()),
    )


@router.message(Command("memory"))
async def memory_handler(message: Message):
    result = await recall(message.from_user.id)
    await message.answer("🧠 Твоя память:\n\n" + result)


@router.message(Command("forget"))
async def forget_handler(message: Message):
    await forget_all(message.from_user.id)
    await message.answer("Память очищена.")


@router.message(Command("clear"))
async def clear_handler(message: Message):
    from memory import reset_history

    await reset_history(message.from_user.id)
    await message.answer("История переписки очищена.")


@router.callback_query(F.data == "menu_chat")
async def chat_menu(callback: CallbackQuery):
    user_modes[callback.from_user.id] = "chat"
    await callback.message.answer("🤖 Напиши свой вопрос.")
    await callback.answer()


@router.callback_query(F.data == "menu_homework")
async def homework_menu_handler(callback: CallbackQuery):
    await callback.message.answer(
        "Выбери режим домашнего задания:",
        reply_markup=homework_menu(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("hw_"))
async def homework_mode_handler(callback: CallbackQuery):
    mode = callback.data.replace("hw_", "")
    user_modes[callback.from_user.id] = f"homework:{mode}"

    await callback.message.answer(
        "Теперь отправь фотографию задания "
        "или напиши его текстом."
    )
    await callback.answer()


@router.callback_query(F.data == "menu_images")
async def images_menu(callback: CallbackQuery):
    await callback.message.answer(
        "🎨 Генерация изображений будет доступна "
        "после подключения сервиса."
    )
    await callback.answer()


@router.callback_query(F.data == "menu_documents")
async def documents_menu(callback: CallbackQuery):
    await callback.message.answer(
        "📄 Напиши, какой документ или презентацию "
        "нужно будет создать. Генератор подключим отдельно."
    )
    await callback.answer()


@router.callback_query(F.data == "menu_apps")
async def apps_menu(callback: CallbackQuery):
    user_modes[callback.from_user.id] = "apps"

    await callback.message.answer(
        "🔎 Опиши игру или приложение, которое ищешь.\n\n"
        "Можно написать название или описать своими словами."
    )
    await callback.answer()


@router.callback_query(F.data == "menu_memory")
async def memory_menu(callback: CallbackQuery):
    result = await recall(callback.from_user.id)
    await callback.message.answer("🧠 Твоя память:\n\n" + result)
    await callback.answer()


@router.callback_query(F.data == "menu_settings")
async def settings_menu(callback: CallbackQuery):
    await callback.message.answer(
        "⚙️ Настройки\n\n"
        "Выбор модели: /models\n"
        "Очистка истории: /clear\n"
        "Очистка памяти: /forget"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("model_"))
async def choose_model(callback: CallbackQuery):
    model_id = callback.data.replace("model_", "")

    models = get_available_models()

    if model_id not in models:
        await callback.answer("Модель недоступна.", show_alert=True)
        return

    await set_model(callback.from_user.id, model_id)

    await callback.answer("Модель выбрана!")

    await callback.message.answer(
        f"Теперь используется модель: {models[model_id]['name']}"
    )


@router.callback_query(F.data.startswith("platform_"))
async def choose_platform(callback: CallbackQuery):
    platform = callback.data.replace("platform_", "")
    user_platforms[callback.from_user.id] = platform

    await callback.message.answer(
        "Отлично! Теперь напиши название игры "
        "или опиши её своими словами."
    )

    user_modes[callback.from_user.id] = "apps"
    await callback.answer()


@router.message(F.photo)
async def photo_handler(message: Message):
    user_id = message.from_user.id
    mode = user_modes.get(user_id, "homework:solve")

    if not mode.startswith("homework:"):
        await message.answer(
            "Фотографии сейчас принимаются в режиме домашки. "
            "Открой раздел «Домашка»."
        )
        return

    status = await message.answer("📷 Анализирую задание...")

    photo = message.photo[-1]
    file = await message.bot.get_file(photo.file_id)
    downloaded = await message.bot.download_file(file.file_path)

    image_bytes = downloaded.read()

    homework_mode = mode.split(":")[1]

    user = await get_user(user_id)
    model_id = user[3] if user else "gemini"

    answer = await process_homework(
        question=message.caption or "Реши задание на фотографии.",
        image_bytes=image_bytes,
        mode=homework_mode,
        model_id=model_id,
    )

    await status.edit_text(answer[:4000])


@router.message(F.text)
async def text_handler(message: Message):
    user_id = message.from_user.id
    text = message.text.strip()

    mode = user_modes.get(user_id, "chat")

    if text.lower().startswith("запомни "):
        information = text[8:].strip()
        await remember(user_id, information)
        await message.answer("🧠 Сохранил в твою память.")
        return

    if mode == "apps":
        status = await message.answer("🔎 Ищу подходящие варианты...")

        platform = user_platforms.get(user_id, "all")

        result = await smart_game_search(
            query=text,
            platform=platform,
        )

        await status.edit_text(
            format_app_results(result)[:4000],
            disable_web_page_preview=True,
        )
        return

    if mode.startswith("homework:"):
        homework_mode = mode.split(":")[1]

        user = await get_user(user_id)
        model_id = user[3] if user else "gemini"

        answer = await process_homework(
            question=text,
            mode=homework_mode,
            model_id=model_id,
        )

        await message.answer(answer[:4000])
        return

    status = await message.answer("🤖 AI 914 думает...")

    user = await get_user(user_id)
    model_id = user[3] if user else "chatgpt"

    history = await build_context(user_id)

    history.append({
        "role": "user",
        "content": text,
    })

    answer = await generate_response(
        messages=history,
        model_id=model_id,
    )

    await add_to_history(user_id, "user", text)
    await add_to_history(user_id, "assistant", answer)

    await status.edit_text(answer[:4000])
