import asyncio
import os
import requests
import logging

from aiogram import Bot, Dispatcher, types

TOKEN = os.getenv("TELEGRAM_TOKEN")
API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")

logger = logging.getLogger(__name__)

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message()
async def handle_message(message: types.Message):
    password = message.text.strip()

    resp = requests.post(
        f"{API_URL}/submit-password",
        params={"password": password},
        headers={"x-api-key": API_KEY},
    )

    if resp.status_code == 403:
        await message.answer("❌ Forbidden")

    if resp.status_code != 200:
        await message.answer("❌ No active alarm")
        return

    data = resp.json()

    if data["status"] == "disarm":
        await message.answer("✅ Disarmed")
    elif data["status"] == "bad":
        await message.answer("❌ Wrong Password")
    else:
        await message.answer("⏱ Time is over")


async def main():
    logger.info("Starting bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())