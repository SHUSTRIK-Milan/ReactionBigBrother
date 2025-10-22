from typing import Optional
from src.database.models import UsersBase, Users, UsersUpdate, Chats
import src.repo.users as RepoUsers


async def check_exist(user_id: int):
    return await RepoUsers.read_user(user_id)


async def create_user(user: UsersBase):
    exist_user = await check_exist(user.id) # type: ignore
    if exist_user:
        return exist_user

    user = await RepoUsers.create_user(Users.model_validate(user))
    return user


async def read_user(user_id: int) -> Optional[Users]:
    exist_user = await check_exist(user_id)
    if not exist_user:
        return None
    
    user = await RepoUsers.read_user(user_id)
    return user


async def update_user(user_id: int, user_update: UsersUpdate):
    exist_user = await check_exist(user_id)
    if not exist_user:
        return None

    await RepoUsers.update_user(exist_user, user_update)
    return True


async def delete_user(user_id: int):
    exist_user = await check_exist(user_id)
    if not exist_user:
        return None

    await RepoUsers.delete_user(exist_user)
    return True
