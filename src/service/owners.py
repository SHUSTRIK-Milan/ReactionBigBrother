from typing import Optional
from src.database.models import OwnersBase, Owners, OwnersUpdate
from sqlalchemy.ext.asyncio import AsyncSession
import src.repo.owners as RepoOwners


async def check_exist(owner_id: int, session: AsyncSession):
    return await RepoOwners.read_owner(owner_id, session)


async def create_owner(owner: OwnersBase, session: AsyncSession):
    exist_owner = await check_exist(owner.id, session)
    if exist_owner:
        return exist_owner

    owner = await RepoOwners.create_owner(Owners.model_validate(owner), session)
    return owner


async def read_owner(owner_id: int, session: AsyncSession) -> Optional[Owners]:
    exist_owner = await check_exist(owner_id, session)
    if not exist_owner:
        return None
    
    owner = await RepoOwners.read_owner(owner_id, session)
    return owner


async def update_owner(owner_id: int, owner_update: OwnersUpdate, session: AsyncSession):
    exist_owner = await check_exist(owner_id, session)
    if not exist_owner:
        return None

    await RepoOwners.update_owner(exist_owner, owner_update, session)
    return True


async def delete_owner(owner_id: int, session: AsyncSession):
    exist_owner = await check_exist(owner_id, session)
    if not exist_owner:
        return None

    await RepoOwners.delete_owner(exist_owner, session)
    return True


async def check_register(owner_id: int, session: AsyncSession):
    return await create_owner(OwnersBase(id=owner_id), session)