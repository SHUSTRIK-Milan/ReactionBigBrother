from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from src.database.main import make_session
from src.database.models import ChatsBase, Chats, ChatsUpdate
from sqlalchemy.orm import selectinload, joinedload


async def create_chat(chat: Chats, session: AsyncSession):
    session.add(chat)
    await session.flush()
    await session.refresh(chat, attribute_names=["users", "owner"])
    return chat


async def read_chat(chat_id: int, session: AsyncSession):
    query = (
        select(Chats)
        .options(selectinload(Chats.users))  # type: ignore
        .options(joinedload(Chats.owner))  # type: ignore
        .where(Chats.id == chat_id)
    )
    res = await session.execute(query)
    chat = res.scalars().first()
    return chat
    

async def read_chats(chat_id: int, session: AsyncSession):
    query = (
        select(Chats)
        .options(selectinload(Chats.users))  # type: ignore
        .options(joinedload(Chats.owner))  # type: ignore
        .where(Chats.chat_id == chat_id)
    )
    res = await session.execute(query)
    chats = res.scalars().all()
    return chats


async def update_chat(chat: Chats, chat_update: ChatsUpdate, session: AsyncSession):
    if chat_update.owner_id:
        chat.owner_id = chat_update.owner_id
    if chat_update.users != None:
        chat.users = chat_update.users

    await session.flush()
    return chat


async def delete_chat(chat: Chats, session: AsyncSession):
    await session.delete(chat)
    await session.flush()
