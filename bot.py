import os
import asyncio
import subprocess
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command

TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN, base_url="https://renewed-mindfulness-production.up.railway.app/bot")
dp = Dispatcher()

@dp.message(Command("start"))
async def start(msg: types.Message):
    await msg.answer("سلام! ویدیو یا آهنگ بفرست تا کم‌حجمش کنم")

@dp.message(F.video | F.document | F.audio | F.voice)
async def compress(msg: types.Message):
    await msg.answer("دارم دانلود میکنم... صبر کن")
    try:
        if msg.video:
            file_id = msg.video.file_id
            is_video = True
        elif msg.document:
            file_id = msg.document.file_id
            is_video = True
        elif msg.audio:
            file_id = msg.audio.file_id
            is_video = False
        else:
            file_id = msg.voice.file_id
            is_video = False
        file = await bot.get_file(file_id)
        input_path = f"in_{msg.from_user.id}"
        output_path = f"out_{msg.from_user.id}.mp4" if is_video else f"out_{msg.from_user.id}.opus"
        await bot.download_file(file.file_path, input_path)
        await msg.answer("دارم فشرده میکنم...")
        if is_video:
            subprocess.run(["ffmpeg", "-i", input_path, "-vcodec", "libx265", "-crf", "28", "-preset", "medium", "-acodec", "aac", "-b:a", "128k", output_path])
        else:
            subprocess.run(["ffmpeg", "-i", input_path, "-codec:a", "libopus", "-b:a", "96k", output_path])
        await msg.answer_document(types.FSInputFile(output_path), caption="تمام شد")
        os.remove(input_path)
        os.remove(output_path)
    except Exception as e:
        await msg.answer(f"خطا: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
