from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from src.config import TOKEN, WEBHOOK_URL


bot = Bot(token=TOKEN)  # type: ignore
dp = Dispatcher()


import src.bot.events