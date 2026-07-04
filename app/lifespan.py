from contextlib import asynccontextmanager
from app.core.logger import setup_logger
from fastapi import FastAPI
from redis.asyncio.sentinel import Sentinel
from app.core.config import get_settings
from app.core.cache import Cache, create_sentinel, create_master_redis, create_slave_redis

from app.db.session import create_write_engine, create_read_engine, create_session_factory
from app.container import container

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 在这里执行应用启动时的初始化操作，例如连接数据库、设置缓存等
    setup_logger()
    container.sentinel = create_sentinel()
    container.redis_master = create_master_redis(container.sentinel)
    #container.redis_slave = create_slave_redis(container.sentinel)
    container.cache = Cache(container.redis_master)
    container.write_engine = create_write_engine()
    container.read_engine = create_read_engine()
    container.write_session_factory = create_session_factory(container.write_engine)
    container.read_session_factory = create_session_factory(container.read_engine)
    yield
    # 在这里执行应用关闭时的清理操作，例如关闭数据库连接、清理缓存等
    await container.cache.close()
    await container.write_engine.dispose()
    await container.read_engine.dispose()

