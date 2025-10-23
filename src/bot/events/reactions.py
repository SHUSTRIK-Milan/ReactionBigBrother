from sqlalchemy.ext.asyncio import AsyncSession
from src.config import TOKEN
from src.bot.main import bot, dp
from typing import Any, Awaitable, Callable, Dict
from aiogram.types import MessageReactionCountUpdated

import src.service as Service
import src.database.models as Models


@dp.message_reaction_count.middleware()  # type: ignore
async def transaction_middleware(
    handler: Callable[[MessageReactionCountUpdated, Dict[str, Any]], Awaitable[Any]],
    event: MessageReactionCountUpdated,
    data: Dict[str, Any],
) -> Any:
    return await handler(event, data)


@dp.message_reaction_count()
async def alarmOfReaction(message: MessageReactionCountUpdated, session: AsyncSession):
    chat = None
    owner = None
    chats = await Service.read_chats(message.chat.id, session)
    
    if not chats:
        return

    for chat in chats:
        owner = await Service.check_register(chat.owner_id, session)
        if owner:
            reactions = []
            for reaction in message.reactions:
                reactions.append(f"{reaction.type.emoji} x{reaction.total_count}")  # type: ignore
            reactions_str = "\n".join(reactions)

            users = []
            for user in chat.users:
                users.append(f"@{user.username}")
            users_str = "\n".join(users)

            if message.chat.username:
                message_url = f"https://t.me/{message.chat.username}/{message.message_id}"
            else:
                message_url = f"https://t.me/c/{str(message.chat.id)[4:]}/{message.message_id}"

            await bot.send_message(
                chat_id=owner.id,  # type: ignore
                text=f"""
New reaction on <a href="{message_url}">message</a>

{reactions_str}

Users:
{users_str}""",
                parse_mode="HTML",
            )
