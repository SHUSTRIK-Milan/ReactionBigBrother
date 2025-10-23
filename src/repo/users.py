from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from src.database.main import make_session
from src.database.models import UsersBase, Users, UsersUpdate
from sqlalchemy.orm import selectinload


async def create_user(user: Users, session: AsyncSession):
    session.add(user)
    await session.flush()
    await session.refresh(user, attribute_names=["chats"])
    return user


async def read_user(user_id: int, session: AsyncSession):
    query = (
        select(Users)
        .options(selectinload(Users.chats))  # type: ignore
        .where(Users.id == user_id)
    )
    res = await session.execute(query)
    user = res.scalars().first()
    user = await session.get(Users, user_id)
    return user


async def update_user(user: Users, user_update: UsersUpdate, session: AsyncSession):
    if user_update.chats != None:
        user.chats = user_update.chats

    session.add(user)
    await session.flush()
    return user


async def delete_user(user: Users, session: AsyncSession):
    await session.delete(user)
    await session.flush()
