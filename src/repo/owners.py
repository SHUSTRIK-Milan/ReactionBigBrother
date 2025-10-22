from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from src.database.main import make_session
from src.database.models import OwnersBase, Owners, OwnersUpdate
from sqlalchemy.orm import selectinload


async def create_owner(owner: Owners, session: AsyncSession):
    session.add(owner)
    await session.commit()
    await session.refresh(owner, attribute_names=["chats"])
    return owner


async def read_owner(owner_id: int, session: AsyncSession):
    query = (
        select(Owners)
        .options(selectinload(Owners.chats))  # type: ignore
        .where(Owners.id == owner_id)
    )
    res = await session.execute(query)
    owner = res.scalars().first()
    return owner


async def update_owner(owner: Owners, owner_update: OwnersUpdate, session: AsyncSession):
    if owner_update.select_chat_id:
        owner.select_chat_id = owner_update.select_chat_id
    if owner_update.chats != None:
        owner.chats = owner_update.chats

    session.add(owner)
    await session.commit()
    return owner


async def delete_owner(owner: Owners, session: AsyncSession):
    await session.delete(owner)
    await session.commit()
