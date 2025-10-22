from aiogram import Bot, Dispatcher, types
from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.config import TOKEN, WEBHOOK_URL
from src.bot.main import bot, dp
from src.database.main import engine
from src.database.models import SQLModel


@asynccontextmanager
async def lifespan(app: FastAPI):
    await bot.set_webhook(url=WEBHOOK_URL, allowed_updates=["message", "message_reaction_count"])  # type: ignore
    print("Webhook set")

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    print("Database will be create")

    yield
    print("Session close")
    await bot.session.close()


app = FastAPI(lifespan=lifespan)


@app.post("/v2/")
async def webhook(update: dict):
    telegram_update = types.Update(**update)
    await dp.feed_update(bot, telegram_update)