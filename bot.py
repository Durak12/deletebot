import os
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import BusinessMessagesDeleted, Message
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

cache: dict[tuple[int, int], dict] = {}

@dp.business_message()
async def on_business_message(message: Message):
    if not message.business_connection_id:
        return
    key = (message.chat.id, message.message_id)
    data = {
        "from_user": message.from_user.full_name if message.from_user else "Unknown",
        "from_id": message.from_user.id if message.from_user else 0,
        "date": message.date.isoformat() if message.date else "",
        "text": message.text or message.caption or "",
        "photo": None,
        "document": None,
        "video": None,
        "voice": None,
        "video_note": None,
    }
    if message.photo:
        data["photo"] = message.photo[-1].file_id
    if message.document:
        data["document"] = message.document.file_id
    if message.video:
        data["video"] = message.video.file_id
    if message.voice:
        data["voice"] = message.voice.file_id
    if message.video_note:
        data["video_note"] = message.video_note.file_id
    cache[key] = data

@dp.edited_business_message()
async def on_edited(message: Message):
    key = (message.chat.id, message.message_id)
    if key in cache:
        cache[key]["text"] = message.text or message.caption or cache[key]["text"]

@dp.deleted_business_messages()
async def on_deleted(update: BusinessMessagesDeleted):
    chat_id = update.chat.id
    for mid in update.message_ids:
        key = (chat_id, mid)
        if key not in cache:
            continue
        data = cache.pop(key)
        text = (
            f"Удалено сообщение от {data['from_user']} (id: {data['from_id']})\n"
            f"Время: {data['date']}\n\n"
            f"{data['text']}"
        )
        if OWNER_ID:
            await bot.send_message(OWNER_ID, text)
            if data["photo"]:
                await bot.send_photo(OWNER_ID, data["photo"], caption="Удалённое фото")
            if data["document"]:
                await bot.send_document(OWNER_ID, data["document"], caption="Удалённый файл")
            if data["video"]:
                await bot.send_video(OWNER_ID, data["video"], caption="Удалённое видео")
            if data["voice"]:
                await bot.send_voice(OWNER_ID, data["voice"], caption="Удалённое голосовое")
            if data["video_note"]:
                await bot.send_video_note(OWNER_ID, data["video_note"])

@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Бот для сохранения удалённых сообщений из личных чатов.\n"
        "1. Создай бота в @BotFather, получи токен.\n"
        "2. Включи Secretary Mode в BotFather.\n"
        "3. Настройки → Аккаунт → Автоматизация чатов → добавь этого бота.\n"
        "4. Выбери личные чаты.\n"
        "Удалённые сообщения (текст, фото, видео, кружки, голосовые, файлы) будут приходить тебе сюда."
    )

async def main():
    await dp.start_polling(
        bot,
        allowed_updates=["business_message", "edited_business_message", "deleted_business_messages", "message"]
    )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
