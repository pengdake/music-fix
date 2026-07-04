from app.main import app
import fakeredis
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
import os
from app.db.base import Base
from app.dependencies.services import get_write_session

test_db_url = "postgresql+asyncpg://app:yX1GEbvyGRT3O6kW7Qhx8Wiznc4OFE2kKSuufJqbgDugXwi4c4tCaCkzUvKIsw2x@192.168.31.71:5432/test"
TEST_DB_URL = os.getenv("TEST_DB_URL", test_db_url)
TEST_ENGINE = create_async_engine(TEST_DB_URL, echo=True, pool_size=10, max_overflow=20)
TestSessionFactory = async_sessionmaker(bind=TEST_ENGINE, expire_on_commit=False, class_=AsyncSession)

@pytest_asyncio.fixture
async def redis_client():
    return await fakeredis.aioredis.FakeRedis(decode_responses=True)

@pytest_asyncio.fixture
async def cache(redis_client):
    from app.core.cache import Cache
    return Cache(redis_client)

@pytest_asyncio.fixture
async def music_service(cache):
    from app.services.music import MusicService
    return MusicService(cache)

@pytest.fixture
def upload_file():
    from fastapi import UploadFile
    from io import BytesIO
    dummy_music_content = b"fake mp3 binary data"  # This is just a header for a WAV file
    mock_file = BytesIO(dummy_music_content)
    return UploadFile(filename="test_music.wav", file=mock_file)

@pytest_asyncio.fixture(scope="function")
async def db_session():
    # 异步创建所有表
    async with TEST_ENGINE.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 创建异步会话
    async with TestSessionFactory() as session:
        yield session
        # 测试结束后可以选择回滚，确保绝对隔离（可选，因为后面会删表）
        await session.rollback()
    
    # 异步删除所有表，清理战场
    async with TEST_ENGINE.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await TEST_ENGINE.dispose()

@pytest_asyncio.fixture
async def async_client(db_session):
    async def override_get_session():
        yield db_session
    app.dependency_overrides[get_write_session] = override_get_session
    transport = ASGITransport(app=app) 
    async with AsyncClient(transport=transport, base_url="http://async-test") as client:
        yield client
    app.dependency_overrides.clear()
