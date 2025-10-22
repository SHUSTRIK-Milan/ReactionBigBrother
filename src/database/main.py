import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

engine = create_async_engine("sqlite+aiosqlite:///database/db.db", echo=False)

make_session = async_sessionmaker(engine, expire_on_commit=False)