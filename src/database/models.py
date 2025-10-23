from sqlmodel import SQLModel, Field, Relationship
from typing import Optional


class ChatsUsersLink(SQLModel, table=True):
    user_id: Optional[int] = Field(
        default=None, foreign_key="users.id", primary_key=True, ondelete="CASCADE"
    )
    chat_id: Optional[int] = Field(
        default=None, foreign_key="chats.id", primary_key=True, ondelete="CASCADE"
    )


class ChatsBase(SQLModel):
    chat_id: int
    title: str
    owner_id: int


class Chats(ChatsBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    users: Optional[list["Users"]] = Relationship(back_populates="chats", link_model=ChatsUsersLink)

    owner_id: int = Field(default=None, foreign_key="owners.id")
    owner: Optional["Owners"] = Relationship(back_populates="chats")


class ChatsUpdate(SQLModel):
    users: Optional[list["Users"]] = None
    owner_id: Optional[int] = None


class UsersBase(SQLModel):
    id: Optional[int]
    username: Optional[str] = "User"


class Users(UsersBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    chats: Optional[list["Chats"]] = Relationship(back_populates="users", link_model=ChatsUsersLink)


class UsersUpdate(SQLModel):
    chats: Optional[list["Chats"]] = None


class OwnersBase(SQLModel):
    id: Optional[int]
    select_chat_id: Optional[int] = None


class Owners(OwnersBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    chats: Optional[list[Chats]] = Relationship(back_populates="owner")


class OwnersUpdate(SQLModel):
    select_chat_id: Optional[int] = None
    chats: Optional[list[Chats]] = None
