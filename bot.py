import os
import uuid
import telebot
import yt_dlp

BOT_TOKEN = "9186147768:AAElEYhJ-c5D7w5-_wnQjVBW-RaoijkUqRc"
bot = telebot.TeleBot(BOT_TOKEN)
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(
        message,
        "Send a video link to download it without a watermark"
    )

@bot.message_handler(func=lambda message: True)
def handle_video_download(message):
    url = message.text.strip()
    if not url.startswith(("http://", "https://")):
        bot.reply_to(message, "Please send a valid URL.")
        return
    status_msg = bot.reply_to(message, "Downloading...")
    unique_id = str(uuid.uuid4())
    output_template = os.path.join(DOWNLOAD_DIR, f"{unique_id}.%(ext)s")
    ydl_opts = {
        'outtmpl': output_template,
        'format': 'bestvideo+bestaudio/best]',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
    }
    downloaded_file = None
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            downloaded_file = ydl.prepare_filename(info)
        if not downloaded_file or not os.path.exists(downloaded_file):
            bot.edit_message_text("Failed to locate file.", message.chat.id, status_msg.message_id)
            return
        bot.edit_message_text("Uploading video...", message.chat.id, status_msg.message_id)
        with open(downloaded_file, 'rb') as video_file:
            bot.send_video(message.chat.id, video_file)
        bot.delete_message(message.chat.id, status_msg.message_id)
    except Exception as e:
        bot.edit_message_text(f"Error: {str(e)[:100]}", message.chat.id, status_msg.message_id)
    finally:
        if downloaded_file and os.path.exists(downloaded_file):
            os.remove(downloaded_file)

if __name__ == "__main__":
    bot.infinity_polling()

