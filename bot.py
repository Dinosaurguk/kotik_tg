from telegram import Update, InputFile
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
import os

TOKEN = ""
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

os.makedirs("voi", exist_ok=True)
VOICE_PATH = "voi/meow.ogg"

async def save_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    file = None
    filename = None
    try:
        if message.document:
            file = await context.bot.get_file(message.document.file_id)
            filename = message.document.file_name
        elif message.photo:
            file = await context.bot.get_file(message.photo[-1].file_id)
            filename = f"photo_{message.message_id}.jpg"
        elif message.audio:
            file = await context.bot.get_file(message.audio.file_id)
            filename = message.audio.file_name or f"audio_{message.message_id}.mp3"
        elif message.voice:
            file = await context.bot.get_file(message.voice.file_id)
            filename = f"voice_{message.message_id}.ogg"

        if file and filename:
            path = os.path.join(DOWNLOAD_DIR, filename)
            await file.download(path) 
            await update.message.reply_text(f"Файл '{filename}' сохранён.")
    except Exception as e:
        print("Ошибка сохранения файла:", e)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Напиши 'кот', чтобы получить фото кота, 'мяу' — голосовое.\n"
        "Отправь файл и он сохранится.\n"
        "'оценка' для Ф.И.\n"
        "есть реакция на стикеры"
    )

async def send_meow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        voice = InputFile(VOICE_PATH)
        await update.message.reply_voice(voice)
    except Exception as e:
        pass

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower().strip()

    if text == "кот":
        CAT_PHOTO_URL = "https://avatars.mds.yandex.net/i?id=2862dc51d81e12587500f9fd534b7776_l-4466702-images-thumbs&n=13"
        await update.message.reply_photo(CAT_PHOTO_URL)
    elif text == "мяу":
        await send_meow(update, context)
    elif text == "оценка":
        await update.message.reply_text("Решетников Тимур")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL | filters.AUDIO | filters.VOICE, save_file))
    app.add_handler(MessageHandler(filters.Sticker.ALL,
                                   lambda update, context: context.bot.send_message(chat_id=update.message.chat.id, text="стикер")))

    app.run_polling()

if __name__ == "__main__":
    main()
