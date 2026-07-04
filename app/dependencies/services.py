

from app.services.music import MusicService
from fastapi import Request, Depends
from app.core.cache import Cache
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_users.db import SQLAlchemyUserDatabase
from app.models.user import User
from app.container import container

def get_cache(request: Request)-> Cache:
    return request.app.state.cache

def get_music_service(cache: Cache = Depends(get_cache)) -> MusicService:
    return MusicService(cache)

async def get_write_session():
    async with container.write_session_factory() as session:
        yield session

async def get_read_session():
    async with container.read_session_factory() as session:
        yield session

async def get_user_write_db(session: AsyncSession = Depends(get_write_session)):
    yield SQLAlchemyUserDatabase(session, User)

async def get_user_read_db(session: AsyncSession = Depends(get_read_session)):
    yield SQLAlchemyUserDatabase(session, User)