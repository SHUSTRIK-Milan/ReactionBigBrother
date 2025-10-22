from typing import Any, Awaitable, Callable, Dict
from sqlalchemy.ext.asyncio import AsyncSession

from aiogram.types import (
    Update,
    Message,
    KeyboardButtonRequestChat,
    KeyboardButtonRequestUsers,
    ChatShared,
    UsersShared,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ChatAdministratorRights,
)
from aiogram import F
from aiogram.filters import Command
from src.bot.main import bot, dp
import src.service as Service
import src.database.models as Models


@dp.message.middleware()  # type: ignore
async def transaction_middleware(
    handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
    event: Message,
    data: Dict[str, Any],
) -> Any:
    owner = await Service.check_register(event.chat.id)
    data["owner"] = owner
    return await handler(event, data)


async def chat_command(message: Message, request_id: int, desc: str):
    reqChat = KeyboardButtonRequestChat(
        request_id=request_id,
        chat_is_channel=True,
        chat_is_created=True,
        request_title=True,
        bot_administrator_rights=ChatAdministratorRights(
            is_anonymous=False,
            can_manage_chat=True,
            can_delete_messages=False,
            can_manage_video_chats=False,
            can_restrict_members=False,
            can_promote_members=False,
            can_change_info=False,
            can_invite_users=False,
            can_post_stories=False,
            can_edit_stories=False,
            can_delete_stories=False,
        ),
    )
    keyBtn = KeyboardButton(text="Select channel", request_chat=reqChat)
    repKey = ReplyKeyboardMarkup(
        keyboard=[[keyBtn]], resize_keyboard=True, one_time_keyboard=True
    )

    await bot.send_message(
        chat_id=message.chat.id,
        text=f"Let's start watching.\n{desc}",
        reply_markup=repKey,
    )


@dp.message(Command("start"))
async def start_command(message: Message):
    await chat_command(message, 1, "Select channel for start watching")


@dp.message(Command("stop"))
async def stop_command(message: Message):
    await chat_command(message, 2, "Select channel for stop watching")


async def users_command(message: Message, owner: Models.Owners, request_id: int, desc: str):
    if not owner or not owner.select_chat_id:
        await bot.send_message(
            chat_id=message.chat.id, text="Channel not selected.\nUse /start command"
        )
        return

    reqUsers = KeyboardButtonRequestUsers(
        request_id=request_id, user_is_bot=False, max_quantity=10, request_username=True
    )
    keyBtn = KeyboardButton(text="Select user(s)", request_users=reqUsers)
    repKey = ReplyKeyboardMarkup(
        keyboard=[[keyBtn]], resize_keyboard=True, one_time_keyboard=True
    )

    await bot.send_message(
        chat_id=message.chat.id,
        text=f"Select users.\n{desc}",
        reply_markup=repKey,
    )


@dp.message(Command("users"))
async def add_users_command(message: Message, owner: Models.Owners):
    await users_command(
        message, owner, 1, "The status of selected users will be reported when reaction be"
    )


@dp.message(Command("deleteuser"))
async def delete_users_command(message: Message, owner: Models.Owners):
    await users_command(
        message, owner, 2, "Selected users will be delete from watching list of this channel"
    )


@dp.message()
async def service_message(message: Message, owner: Models.Owners, session: AsyncSession):
    chat_shared: ChatShared | None = message.chat_shared
    users_shared: UsersShared | None = message.users_shared

    if not owner:
        return

    if chat_shared:
        if chat_shared.request_id == 1:
            chat = await Service.create_chat(
                owner,
                Models.ChatsBase(
                    chat_id=chat_shared.chat_id,
                    title=chat_shared.title,  # type: ignore
                    owner_id=owner.id,  # type: ignore
                ),
            )

            await Service.update_chat(
                owner, chat.chat_id, Models.ChatsUpdate(owner_id=owner.id)
            )
            await Service.update_owner(
                owner.id, Models.OwnersUpdate(select_chat_id=chat.chat_id)  # type: ignore
            )

            await bot.send_message(
                chat_id=message.chat.id,
                text="Watching is start.\nYou can watch for target people with command /users",
            )
        if chat_shared.request_id == 2:
            chat = await Service.read_chat(owner, chat_shared.chat_id)

            await Service.delete_chat(owner, chat.chat_id)
            await Service.update_owner(
                owner.id, Models.OwnersUpdate(select_chat_id=None)  # type: ignore
            )

            await bot.send_message(
                chat_id=message.chat.id,
                text="Watching is stop.\nYou can add new (select) chat with command /start",
            )

    if users_shared:
        if users_shared.request_id == 1:
            for shared_user in users_shared.users:
                chat = await Service.read_chat(owner, owner.select_chat_id)
                if not chat:
                    return

                exist = False
                for exist_user in chat.users:
                    if exist_user.id == shared_user.user_id:
                        exist = True
                        break
                if exist:
                    await bot.send_message(
                        chat_id=message.chat.id,
                        text=f"User @{shared_user.username} already exist.",
                    )
                    continue

                user = await Service.create_user(
                    Models.UsersBase(
                        id=shared_user.user_id,
                        username=shared_user.username,
                    )
                )

                users = chat.users + [user]

                await Service.update_chat(
                    owner, chat.chat_id, Models.ChatsUpdate(users=users)
                )

            await bot.send_message(
                chat_id=message.chat.id,
                text="Everything is ready.\nBig Brother is watching you.",
            )
        if users_shared.request_id == 2:
            for shared_user in users_shared.users:
                chat = await Service.read_chat(owner, owner.select_chat_id)
                if not chat:
                    return

                exist = False
                for exist_user in chat.users:
                    if exist_user.id == shared_user.user_id:
                        exist = True
                        break
                if not exist:
                    await bot.send_message(
                        chat_id=message.chat.id,
                        text=f"User @{shared_user.username} not exist.",
                    )
                    continue

                user = await Service.read_user(shared_user.user_id)
                users = chat.users
                users.remove(user)

                await Service.update_chat(
                    owner, chat.chat_id, Models.ChatsUpdate(users=users)
                )

            await bot.send_message(
                chat_id=message.chat.id,
                text="Everything is ready.\nBig Brother is watching you.",
            )
