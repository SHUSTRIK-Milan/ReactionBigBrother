from typing import Optional
from sqlmodel import select
from src.database.main import make_session
from src.database.models import UsersBase, Users, UsersUpdate
from sqlalchemy.orm import selectinload


async def create_user(user: Users):
    async with make_session() as session:
        session.add(user)
        await session.commit()
        await session.refresh(user, attribute_names=["chats"])
        return user


async def read_user(user_id: int):
    async with make_session() as session:
        query = (
            select(Users)
            .options(selectinload(Users.chats))  # type: ignore
            .where(Users.id == user_id)
        )
        res = await session.execute(query)
        user = res.scalars().first()
        return user


async def update_user(user: Users, user_update: UsersUpdate):
    async with make_session() as session:
        user = await session.merge(user)
        await session.refresh(user, attribute_names=["chats"])

        if user_update.chats != None:
            merged_chats = []
            for chat in user_update.chats:
                merged_chat = await session.merge(chat)
                merged_chats.append(merged_chat)
            user.chats = merged_chats

        session.add(user)
        await session.commit()
        return user


async def delete_user(user: Users):
    async with make_session() as session:
        await session.delete(user)
        await session.commit()
