from fastapi_users.authentication import AuthenticationBackend
from fastapi_users.authentication import BearerTransport, RedisStrategy


bear_transport = BearerTransport(tokenUrl="user/login")

def get_redis_strategy(app):
    return RedisStrategy(app.state.redis, lifetime_seconds=3600)

auth_backend = AuthenticationBackend(
    name="redis",
    transport=bear_transport,
    get_strategy=get_redis_strategy
)
