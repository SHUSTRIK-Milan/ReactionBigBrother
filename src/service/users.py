from typing import Optional
from src.database.models import UsersBase, Users, UsersUpdate, Chats
from sqlalchemy.ext.asyncio import AsyncSession
import src.repo.users as RepoUsers


async def check_exist(user_id: int, session: AsyncSession):
    return await RepoUsers.read_user(user_id, session)


async def create_user(user: UsersBase, session: AsyncSession):
    exist_user = await check_exist(user.id, session) # type: ignore
    if exist_user:
        return exist_user

    user = await RepoUsers.create_user(Users.model_validate(user), session)
    return user


async def read_user(user_id: int, session: AsyncSession) -> Optional[Users]:
    exist_user = await check_exist(user_id, session)
    if not exist_user:
        return None
    
    user = await RepoUsers.read_user(user_id, session)
    return user


async def update_user(user_id: int, user_update: UsersUpdate, session: AsyncSession):
    exist_user = await check_exist(user_id, session)
    if not exist_user:
        return None

    await RepoUsers.update_user(exist_user, user_update, session)
    return True


async def delete_user(user_id: int, session: AsyncSession):
    exist_user = await check_exist(user_id, session)
    if not exist_user:
        return None

    await RepoUsers.delete_user(exist_user, session)
    return True
