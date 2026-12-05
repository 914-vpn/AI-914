import os
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile
from ai import ask, FreeModelLimit
from database import add_message, history, clear_history, set_limit_notice, get_limit_notice
from keyboards import menu
from documents import make_txt, make_docx, make_pdf

router = Router()
modes = {}

SYSTEM = ("Ты — AI 914, дружелюбный помощник. Отвечай на русском, "
          "объясняй понятно и по шагам. Для школьных заданий показывай ход решения.")

@router.message(CommandStart())
async def start(m: Message):
    modes[m.from_user.id] = "chat"
    await m.answer("Привет! Я AI 914 — бесплатный ИИ-помощник. Выбери режим в меню.", reply_markup=menu())

@router.message(Command("help"))
@router.message(F.text == "ℹ️ Помощь")
async def help_cmd(m: Message):
    await m.answer(
        "Команды:\n/start — меню\n/chat — ИИ-чат\n/homework — помощь с ДЗ\n"
        "/clear — очистить историю\n/limits — информация о лимитах\n"
        "Напиши сообщение в режиме ИИ-чата или выбери помощь с ДЗ."
    )

@router.message(Command("chat"))
@router.message(F.text == "🤖 ИИ-чат")
async def chat_mode(m: Message):
    modes[m.from_user.id] = "chat"
    await m.answer("Режим ИИ-чата включён. Напиши вопрос.")

@router.message(Command("homework"))
@router.message(F.text == "📚 Помощь с ДЗ")
async def homework_mode(m: Message):
    modes[m.from_user.id] = "homework"
    await m.answer("Пришли условие задания текстом. Я объясню решение по шагам.")

@router.message(Command("clear"))
@router.message(F.text == "🧹 Очистить историю")
async def clear(m: Message):
    await clear_history(m.from_user.id)
    await m.answer("История переписки очищена.")

@router.message(Command("limits"))
@router.message(F.text == "📊 Лимиты")
async def limits(m: Message):
    note = await get_limit_notice(m.from_user.id)
    if note:
        await m.answer(f"Последнее сообщение о лимите: {note[0]}\nВремя: {note[1]} (UTC сервера).")
    else:
        await m.answer("Бот ещё не фиксировал превышение лимита. У бесплатных моделей OpenRouter есть ограничения по запросам; точное время сброса API может не сообщать.")

@router.message(F.text == "📄 Создать TXT")
async def txt_help(m: Message):
    modes[m.from_user.id] = "document"
    await m.answer("Отправь текст, и я верну его файлом TXT. Для DOCX/PDF напиши /docx или /pdf перед текстом.")

@router.message(F.text.startswith("/docx "))
async def docx_cmd(m: Message):
    path = make_docx(m.text[6:])
    await m.answer_document(FSInputFile(path))
    os.remove(path)

@router.message(F.text.startswith("/pdf "))
async def pdf_cmd(m: Message):
    path = make_pdf(m.text[5:])
    await m.answer_document(FSInputFile(path))
    os.remove(path)

@router.message(F.text)
async def text_message(m: Message):
    uid = m.from_user.id
    mode = modes.get(uid, "chat")
    if mode == "document":
        path = make_txt(m.text)
        await m.answer_document(FSInputFile(path))
        os.remove(path)
        return
    prompt = m.text
    if mode == "homework":
        prompt = "Помоги решить школьное задание. Объясни каждый шаг и проверь ответ:\n" + prompt
    await add_message(uid, "user", prompt)
    msgs = [{"role":"system","content":SYSTEM}] + await history(uid)
    wait = await m.answer("Думаю…")
    try:
        answer = await ask(msgs)
    except FreeModelLimit as e:
        answer = str(e)
        await set_limit_notice(uid, answer)
    await add_message(uid, "assistant", answer)
    for i in range(0, len(answer), 3900):
        await wait.answer(answer[i:i+3900])
    await wait.delete()

@router.message(F.photo)
async def photo_message(m: Message):
    await m.answer("Пока в этой бесплатной сборке анализ фото не подключён. Можешь переписать условие задания текстом — помогу решить.")
