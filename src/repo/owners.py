from typing import Optional
from sqlmodel import select
from src.database.main import make_session
from src.database.models import OwnersBase, Owners, OwnersUpdate
from sqlalchemy.orm import selectinload


async def create_owner(owner: Owners):
    async with make_session() as session:
        session.add(owner)
        await session.commit()
        await session.refresh(owner, attribute_names=["chats"])
        return owner


async def read_owner(owner_id: int):
    async with make_session() as session:
        query = (
            select(Owners)
            .options(selectinload(Owners.chats))  # type: ignore
            .where(Owners.id == owner_id)
        )
        res = await session.execute(query)
        owner = res.scalars().first()
        return owner


async def update_owner(owner: Owners, owner_update: OwnersUpdate):
    async with make_session() as session:
        owner = await session.merge(owner)
        await session.refresh(owner, attribute_names=["chats"])

        if owner_update.select_chat_id:
            owner.select_chat_id = owner_update.select_chat_id
        if owner_update.chats != None:
            merged_chats = []
            for chat in owner_update.chats:
                merged_chat = await session.merge(chat)
                merged_chats.append(merged_chat)
            owner.chats = merged_chats

        session.add(owner)
        await session.commit()
        return owner


async def delete_owner(owner: Owners):
    async with make_session() as session:
        await session.delete(owner)
        await session.commit()
