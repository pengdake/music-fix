from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.core.config import get_settings

settings = get_settings() 

def create_write_engine():
    db_write_url = settings.database.write_url
    engine = create_async_engine(db_write_url, echo=True, pool_size=10, max_overflow=20)
    return engine

def create_read_engine():
    db_read_url = settings.database.read_url
    engine = create_async_engine(db_read_url, echo=True, pool_size=10, max_overflow=20)
    return engine

def create_session_factory(engine):
    return async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)
