@dp.deleted_business_messages()
async def on_deleted(update: BusinessMessagesDeleted):
    logging.info(f"Deleted messages: {update.message_ids} OWNER_ID={OWNER_ID}")
    chat_id = update.chat.id
    for mid in update.message_ids:
        key = (chat_id, mid)
        if key not in cache:
            logging.info(f"Not in cache: {key}")
            continue
        data = cache.pop(key)
        text = f"Удалено от {data['from_user']} ({data['from_id']})\n{data['date']}\n\n{data['text']}"
        logging.info(f"Sending to {OWNER_ID}: {text[:50]}")
        try:
            if OWNER_ID:
                await bot.send_message(OWNER_ID, text)
                logging.info("Text sent")
                if data["photo"]:
                    await bot.send_photo(OWNER_ID, BufferedInputFile(data["photo"], "photo.jpg"))
                    logging.info("Photo sent")
                if data["video"]:
                    await bot.send_video(OWNER_ID, BufferedInputFile(data["video"], "video.mp4"))
                if data["video_note"]:
                    await bot.send_video_note(OWNER_ID, BufferedInputFile(data["video_note"], "note.mp4"))
                if data["voice"]:
                    await bot.send_voice(OWNER_ID, BufferedInputFile(data["voice"], "voice.ogg"))
                if data["document"]:
                    await bot.send_document(OWNER_ID, BufferedInputFile(data["document"], "file"))
        except Exception as e:
            logging.error(f"Send error: {e}")
