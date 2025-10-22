from typing import Optional
from sqlmodel import select
from src.database.main import make_session
from src.database.models import ChatsBase, Chats, ChatsUpdate
from sqlalchemy.orm import selectinload, joinedload


async def create_chat(chat: Chats):
    async with make_session() as session:
        session.add(chat)
        await session.commit()
        await session.refresh(chat, attribute_names=["users"])
        return chat


async def read_chat(chat_id: int):
    async with make_session() as session:
        query = (
            select(Chats)
            .options(selectinload(Chats.users))  # type: ignore
            .options(joinedload(Chats.owner))  # type: ignore
            .where(Chats.id == chat_id)
        )
        res = await session.execute(query)
        chat = res.scalars().first()
        return chat
    

async def read_chats(chat_id: int):
    async with make_session() as session:
        query = (
            select(Chats)
            .options(selectinload(Chats.users))  # type: ignore
            .options(joinedload(Chats.owner))  # type: ignore
            .where(Chats.chat_id == chat_id)
        )
        res = await session.execute(query)
        chats = res.scalars().all()
        return chats


async def update_chat(chat: Chats, chat_update: ChatsUpdate):
    async with make_session() as session:
        chat = await session.merge(chat)
        await session.refresh(chat, attribute_names=["users"])

        if chat_update.owner_id:
            chat.owner_id = chat_update.owner_id
        if chat_update.users != None:
            merged_users = []
            for user in chat_update.users:
                merged_user = await session.merge(user)
                merged_users.append(merged_user)
            chat.users = merged_users

        await session.commit()
        return chat


async def delete_chat(chat: Chats):
    async with make_session() as session:
        await session.delete(chat)
        await session.commit()
