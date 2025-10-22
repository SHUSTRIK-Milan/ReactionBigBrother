from aiogram import Bot, Dispatcher, types
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from src.config import TOKEN, WEBHOOK_URL
from src.bot.main import bot, dp
from src.database.main import engine, make_session
from src.database.models import SQLModel


async def get_session():
    async with make_session() as session:
        try:
            yield session
            await session.commit() 
        except Exception:
            await session.rollback() 
            raise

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


@app.post("/")
async def webhook(update: dict, session: AsyncSession = Depends(get_session)):
    telegram_update = types.Update(**update)
    await dp.feed_update(bot, telegram_update, session=session)