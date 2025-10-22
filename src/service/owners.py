from typing import Optional
from src.database.models import OwnersBase, Owners, OwnersUpdate
import src.repo.owners as RepoOwners


async def check_exist(owner_id: int):
    return await RepoOwners.read_owner(owner_id)


async def create_owner(owner: OwnersBase):
    exist_owner = await check_exist(owner.id)
    if exist_owner:
        return exist_owner

    owner = await RepoOwners.create_owner(Owners.model_validate(owner))
    return owner


async def read_owner(owner_id: int) -> Optional[Owners]:
    exist_owner = await check_exist(owner_id)
    if not exist_owner:
        return None
    
    owner = await RepoOwners.read_owner(owner_id)
    return owner


async def update_owner(owner_id: int, owner_update: OwnersUpdate):
    exist_owner = await check_exist(owner_id)
    if not exist_owner:
        return None

    await RepoOwners.update_owner(exist_owner, owner_update)
    return True


async def delete_owner(owner_id: int):
    exist_owner = await check_exist(owner_id)
    if not exist_owner:
        return None

    await RepoOwners.delete_owner(exist_owner)
    return True


async def check_register(owner_id: int):
    return await create_owner(OwnersBase(id=owner_id))