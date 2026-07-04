from fastapi import FastAPI
from pydantic_settings import BaseSettings
from pydantic import BaseModel, computed_field
from functools import lru_cache

class RedisSettings(BaseModel):
    sentinel_hosts: list[tuple[str, int]] = [("redis.default.svc", 26379)]
    sentinel_master_name: str = "mymaster"
    password: str = "abc123"

class DatabaseSettings(BaseModel):
    user: str = "app"
    password: str = "yX1GEbvyGRT3O6kW7Qhx8Wiznc4OFE2kKSuufJqbgDugXwi4c4tCaCkzUvKIsw2x"
    db: str = "test"
    #write_svc: str = "cloudnative-postgresql-cluster-rw.default.svc.cluster.local"
    #read_svc: str = "cloudnative-postgresql-cluster-ro.default.svc.cluster.local"
    write_svc: str = "192.168.31.71"
    read_svc: str = "192.168.31.71"
    port: int = 5432

    @computed_field
    @property
    def write_url(self) -> str:
        # 在这里使用 self 来访问其他已经实例化的字段
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.write_svc}:{self.port}/{self.db}"

    @computed_field
    @property
    def read_url(self) -> str:
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.read_svc}:{self.port}/{self.db}"

class Settings(BaseSettings):
    app_name: str = "home_web"
    redis: RedisSettings = RedisSettings()
    database: DatabaseSettings = DatabaseSettings()
    auth_secret: str = "secret"

@lru_cache()
def get_settings():
    return Settings()