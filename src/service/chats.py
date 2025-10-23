from typing import Optional
from src.database.models import ChatsBase, Chats, ChatsUpdate, Owners
from sqlalchemy.ext.asyncio import AsyncSession
import src.repo.chats as RepoChats


def check_exist(owner: Owners, chat_id: int):
    for chat in owner.chats:
        if chat.chat_id == chat_id:
            return chat


async def create_chat(owner: Owners, chat: ChatsBase, session: AsyncSession):
    exist_chat = check_exist(owner, chat.chat_id)
    if exist_chat:
        return exist_chat

    new_chat = await RepoChats.create_chat(Chats.model_validate(chat), session)
    return new_chat


async def read_chat(owner: Owners, chat_id: int, session: AsyncSession) -> Optional[Chats]:
    exist_chat = check_exist(owner, chat_id)
    if not exist_chat:
        return None

    chat = await RepoChats.read_chat(exist_chat.id, session)  # type: ignore
    return chat


async def read_chats(chat_id: int, session: AsyncSession):
    chats = await RepoChats.read_chats(chat_id, session)  # type: ignore
    if not chats:
        return []
    return chats


async def update_chat(owner: Owners, chat_id: int, chat_update: ChatsUpdate, session: AsyncSession):
    exist_chat = check_exist(owner, chat_id)
    if not exist_chat:
        return None

    await RepoChats.update_chat(exist_chat, chat_update, session)
    return True


async def delete_chat(owner: Owners, chat_id: int, session: AsyncSession):
    exist_chat = check_exist(owner, chat_id)
    if not exist_chat:
        return None

    await RepoChats.delete_chat(exist_chat, session)
    return True
