import os
import logging
from io import BytesIO
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import BusinessMessagesDeleted, Message, BufferedInputFile
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

cache: dict[tuple[int, int], dict] = {}

async def download_file(file_id: str) -> bytes | None:
    try:
        file = await bot.get_file(file_id)
        bio = BytesIO()
        await bot.download_file(file.file_path, bio)
        return bio.getvalue()
    except Exception as e:
        logging.error(f"Download failed: {e}")
        return None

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
        "video": None,
        "video_note": None,
        "voice": None,
        "document": None,
    }
    if message.photo:
        data["photo"] = await download_file(message.photo[-1].file_id)
    if message.video:
        data["video"] = await download_file(message.video.file_id)
    if message.video_note:
        data["video_note"] = await download_file(message.video_note.file_id)
    if message.voice:
        data["voice"] = await download_file(message.voice.file_id)
    if message.document:
        data["document"] = await download_file(message.document.file_id)
    cache[key] = data

@dp.deleted_business_messages()
async def on_deleted(update: BusinessMessagesDeleted):
    chat_id = update.chat.id
    for mid in update.message_ids:
        key = (chat_id, mid)
        if key not in cache:
            continue
        data = cache.pop(key)
        text = (
            f"Удалено от {data['from_user']} (id: {data['from_id']})\n"
            f"{data['date']}\n\n{data['text']}"
        )
        if OWNER_ID:
            await bot.send_message(OWNER_ID, text)
            if data["photo"]:
                await bot.send_photo(OWNER_ID, BufferedInputFile(data["photo"], "photo.jpg"), caption="Удалённое фото")
            if data["video"]:
                await bot.send_video(OWNER_ID, BufferedInputFile(data["video"], "video.mp4"), caption="Удалённое видео")
            if data["video_note"]:
                await bot.send_video_note(OWNER_ID, BufferedInputFile(data["video_note"], "note.mp4"))
            if data["voice"]:
                await bot.send_voice(OWNER_ID, BufferedInputFile(data["voice"], "voice.ogg"), caption="Удалённое голосовое")
            if data["document"]:
                await bot.send_document(OWNER_ID, BufferedInputFile(data["document"], "file"), caption="Удалённый файл")

@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer("Бот сохраняет удалённые и самоуничтожающиеся сообщения.")

async def main():
    await dp.start_polling(bot, allowed_updates=["business_message", "deleted_business_messages", "message"])

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
