
import json
import re

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, FSInputFile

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
    forget,
    build_context,
    save_chat_message,
    clear_chat_history,
)

from ai import generate_response
from homework import process_homework
from apps import smart_game_search, format_app_results
from image_handler import create_user_image, download_image
from document_handler import (
    create_user_document,
    create_user_presentation,
)
from utils import split_text

router = Router()

user_modes = {}
user_platforms = {}


async def send_long_message(message, text):
    for part in split_text(text):
        await message.answer(
            part,
            disable_web_page_preview=True,
        )


async def get_selected_model(user_id):
    await save_user(user_id)
    user = await get_user(user_id)

    model_id = user[3] if user else "chatgpt"

    if model_id not in get_available_models():
        model_id = "chatgpt"

    return model_id


def extract_json(text):
    text = text.strip()

    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
        text = text.rsplit("```", 1)[0]

    return json.loads(text)


async def generate_presentation(user_text, model_id):
    prompt = f"""
Создай качественную презентацию PowerPoint по запросу:

{user_text}

Подготовь от 5 до 10 содержательных слайдов.
Первый слайд должен быть титульным.
Последний слайд должен содержать выводы.

Верни только JSON следующего формата:

{{
  "slides": [
    {{
      "title": "Название слайда",
      "content": "Текст слайда"
    }}
  ]
}}

Не используй Markdown.
Не добавляй текст за пределами JSON.
"""

    answer = await generate_response(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model_id=model_id,
    )

    if not answer or answer.startswith("Ошибка"):
        return None

    try:
        data = extract_json(answer)
        slides = data.get("slides")

        if not isinstance(slides, list):
            return None

        slides = [
            slide
            for slide in slides
            if isinstance(slide, dict)
            and isinstance(slide.get("title"), str)
            and isinstance(slide.get("content"), str)
        ]

        if not 1 <= len(slides) <= 20:
            return None

        return slides

    except (ValueError, TypeError, AttributeError):
        return None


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
    memories = await recall(message.from_user.id)

    if not memories:
        await message.answer("🧠 Твоя память пока пуста.")
        return

    result = "\n".join(f"• {item}" for item in memories)

    await send_long_message(
        message,
        "🧠 Твоя память:\n\n" + result,
    )


@router.message(Command("forget"))
async def forget_handler(message: Message):
    await forget(message.from_user.id)
    await message.answer("Память очищена.")


@router.message(Command("clear"))
async def clear_handler(message: Message):
    await clear_chat_history(message.from_user.id)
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
        "Отправь фотографию задания или напиши его текстом."
    )

    await callback.answer()


@router.callback_query(F.data == "menu_images")
async def images_menu(callback: CallbackQuery):
    user_modes[callback.from_user.id] = "images"

    await callback.message.answer(
        "🎨 Опиши изображение, которое хочешь создать."
    )

    await callback.answer()


@router.callback_query(F.data == "menu_documents")
async def documents_menu(callback: CallbackQuery):
    user_modes[callback.from_user.id] = "documents"

    await callback.message.answer(
        "📄 Напиши, что нужно создать.\n\n"
        "Можно заказать документ или презентацию PowerPoint."
    )

    await callback.answer()


@router.callback_query(F.data == "menu_apps")
async def apps_menu(callback: CallbackQuery):
    await callback.message.answer(
        "На какой платформе ищем игры и приложения?",
        reply_markup=platform_menu(),
    )

    await callback.answer()


@router.callback_query(F.data == "menu_memory")
async def memory_menu(callback: CallbackQuery):
    memories = await recall(callback.from_user.id)

    if not memories:
        await callback.message.answer("🧠 Твоя память пока пуста.")
    else:
        result = "\n".join(f"• {item}" for item in memories)

        await send_long_message(
            callback.message,
            "🧠 Твоя память:\n\n" + result,
        )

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
        await callback.answer(
            "Модель недоступна.",
            show_alert=True,
        )
        return

    await save_user(
        callback.from_user.id,
        callback.from_user.username,
        callback.from_user.first_name,
    )

    await set_model(callback.from_user.id, model_id)

    await callback.answer("Модель выбрана!")

    await callback.message.answer(
        f"Теперь используется модель: {models[model_id]['name']}"
    )


@router.callback_query(F.data.startswith("platform_"))
async def choose_platform(callback: CallbackQuery):
    platform = callback.data.replace("platform_", "")

    if platform not in ("android", "iphone", "all"):
        await callback.answer("Неизвестная платформа.")
        return

    user_platforms[callback.from_user.id] = platform
    user_modes[callback.from_user.id] = "apps"

    await callback.message.answer(
        "Теперь напиши название игры или опиши её своими словами."
    )

    await callback.answer()


@router.message(F.photo)
async def photo_handler(message: Message):
    user_id = message.from_user.id
    mode = user_modes.get(user_id, "chat")

    if not mode.startswith("homework:"):
        await message.answer(
            "Фотографии заданий принимаются в разделе «Домашка»."
        )
        return

    status = await message.answer("📷 Анализирую задание...")

    try:
        photo = message.photo[-1]
        file = await message.bot.get_file(photo.file_id)
        downloaded = await message.bot.download_file(file.file_path)
        image_bytes = downloaded.read()

        if len(image_bytes) > 10 * 1024 * 1024:
            await status.edit_text(
                "Фотография слишком большая. Максимум — 10 МБ."
            )
            return

        model_id = await get_selected_model(user_id)

        answer = await process_homework(
            question=message.caption or "Реши задание на фотографии.",
            image_bytes=image_bytes,
            mode=mode.split(":")[1],
            model_id=model_id,
        )

        await send_long_message(message, answer)
        await status.delete()

    except Exception:
        await status.edit_text(
            "Не удалось обработать фотографию. Попробуй ещё раз."
        )


@router.message(F.text)
async def text_handler(message: Message):
    user_id = message.from_user.id
    user_text = message.text.strip()

    if not user_text:
        return

    mode = user_modes.get(user_id, "chat")

    if user_text.lower().startswith("запомни "):
        information = user_text[8:].strip()

        if information:
            await remember(user_id, information)
            await message.answer("🧠 Сохранил в твою память.")
        else:
            await message.answer("Напиши, что именно нужно запомнить.")

        return

    if mode == "images":
        status = await message.answer("🎨 Создаю изображение...")

        try:
            result = await create_user_image(user_text)

            if not result.get("success"):
                await status.edit_text(
                    result.get("error", "Не удалось создать изображение.")
                )
                return

            image_bytes = await download_image(result.get("url"))

            if not image_bytes:
                await status.edit_text(
                    "Не удалось загрузить готовое изображение."
                )
                return

            await message.answer_photo(
                photo=image_bytes,
                caption="👑 AI 914 — твоё изображение готово!",
            )

            await status.delete()

        except Exception:
            await status.edit_text("Ошибка генерации изображения.")

        return

    if mode == "apps":
        status = await message.answer("🔎 Ищу подходящие варианты...")

        try:
            model_id = await get_selected_model(user_id)

            result = await smart_game_search(
                query=user_text,
                platform=user_platforms.get(user_id, "all"),
                model_id=model_id,
            )

            await send_long_message(
                message,
                format_app_results(result),
            )

            await status.delete()

        except Exception:
            await status.edit_text(
                "Не удалось выполнить поиск. Попробуй ещё раз."
            )

        return

    if mode == "documents":
        status = await message.answer("📄 Подготавливаю файл...")

        try:
            model_id = await get_selected_model(user_id)

            is_presentation = bool(
                re.search(r"презентац|powerpoint|pptx", user_text, re.I)
            )

            if is_presentation:
                slides = await generate_presentation(
                    user_text,
                    model_id,
                )

                if not slides:
                    await status.edit_text(
                        "Не удалось подготовить структуру презентации. "
                        "Попробуй уточнить тему."
                    )
                    return

                result = create_user_presentation(
                    title="AI_914_presentation",
                    slides=slides,
                )

            else:
                content = await generate_response(
                    messages=[
                        {
                            "role": "user",
                            "content": (
                                "Подготовь готовый документ по запросу. "
                                "Пиши структурированно, с заголовками.\n\n"
                                + user_text
                            ),
                        }
                    ],
                    model_id=model_id,
                )

                if not content or content.startswith("Ошибка"):
                    await status.edit_text(
                        content or "Не удалось подготовить текст."
                    )
                    return

                result = create_user_document(
                    title="AI_914_document",
                    content=content,
                    file_type="docx",
                )

            if not result["success"]:
                await status.edit_text(result["error"])
                return

            await message.answer_document(
                FSInputFile(
                    result["path"],
                    filename=result["filename"],
                ),
                caption=(
                    "👑 Твоя презентация готова!"
                    if is_presentation
                    else "👑 Твой документ готов!"
                ),
            )

            await status.delete()

        except Exception:
            await status.edit_text(
                "Не удалось создать файл. Попробуй ещё раз."
            )

        return

    status = await message.answer("🤖 AI 914 думает...")

    try:
        model_id = await get_selected_model(user_id)

        if mode.startswith("homework:"):
            answer = await process_homework(
                question=user_text,
                mode=mode.split(":")[1],
                model_id=model_id,
            )

        else:
            history = await build_context(user_id)

            history.append({
                "role": "user",
                "content": user_text,
            })

            answer = await generate_response(
                messages=history,
                model_id=model_id,
            )

            await save_chat_message(user_id, "user", user_text)
            await save_chat_message(user_id, "assistant", answer)

        await send_long_message(message, answer)
        await status.delete()

    except Exception:
        await status.edit_text(
            "Произошла ошибка. Попробуй ещё раз."
        )
