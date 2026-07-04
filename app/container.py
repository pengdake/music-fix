from redis.asyncio import Redis
from redis.asyncio.sentinel import Sentinel
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, AsyncSession
from app.core.cache import Cache

class Container:

    sentinel: Sentinel | None = None

    redis_master: Redis | None = None

    redis_slave: Redis | None = None

    write_engine: AsyncEngine | None = None

    read_engine: AsyncEngine | None = None

    write_session_factory: async_sessionmaker[AsyncSession] | None = None

    read_session_factory: async_sessionmaker[AsyncSession] | None = None

    cache: Cache | None = None

container = Container()