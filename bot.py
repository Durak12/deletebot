@dp.business_message()
async def on_business_message(message: Message):
    logging.info(f"BUSINESS MSG: {message.message_id} has_photo={bool(message.photo)} has_video={bool(message.video)} has_video_note={bool(message.video_note)} protected={getattr(message, 'has_protected_content', None)}")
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
        logging.info("Downloading photo...")
        data["photo"] = await download_file(message.photo[-1].file_id)
        logging.info(f"Photo downloaded: {data['photo'] is not None}")
    if message.video:
        logging.info("Downloading video...")
        data["video"] = await download_file(message.video.file_id)
        logging.info(f"Video downloaded: {data['video'] is not None}")
    if message.video_note:
        logging.info("Downloading video_note...")
        data["video_note"] = await download_file(message.video_note.file_id)
        logging.info(f"Video_note downloaded: {data['video_note'] is not None}")
    if message.voice:
        data["voice"] = await download_file(message.voice.file_id)
    if message.document:
        data["document"] = await download_file(message.document.file_id)
    cache[key] = data
    logging.info(f"Cached key {key}")
