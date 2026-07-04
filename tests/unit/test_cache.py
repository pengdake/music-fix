import pytest
import json
from app.core.cache import Cache


async def test_cache_set_and_get(redis_client):
    cache = Cache(redis_client)
    await cache.set("test_key", {"foo": "bar"})
    result = await cache.get("test_key")
    assert result == {"foo": "bar"}


async def test_cache_get_missing_key(redis_client):
    cache = Cache(redis_client)
    result = await cache.get("nonexistent_key")
    assert result is None


async def test_cache_get_none_value(redis_client):
    cache = Cache(redis_client)
    await redis_client.set("null_key", json.dumps(None))
    result = await cache.get("null_key")
    assert result is None


async def test_cache_overwrite(redis_client):
    cache = Cache(redis_client)
    await cache.set("overwrite_key", {"first": "value"})
    await cache.set("overwrite_key", {"second": "value"})
    result = await cache.get("overwrite_key")
    assert result == {"second": "value"}


async def test_cache_delete(redis_client):
    cache = Cache(redis_client)
    await cache.set("delete_key", "to_delete")
    await cache.delete("delete_key")
    result = await cache.get("delete_key")
    assert result is None


async def test_cache_delete_missing_key(redis_client):
    cache = Cache(redis_client)
    await cache.delete("already_gone")


async def test_cache_expiry(redis_client):
    cache = Cache(redis_client)
    await cache.set("expire_key", {"data": "ephemeral"}, expire=1)
    result = await cache.get("expire_key")
    assert result == {"data": "ephemeral"}
    import asyncio
    await asyncio.sleep(1.1)
    result = await cache.get("expire_key")
    assert result is None


async def test_cache_close(redis_client):
    cache = Cache(redis_client)
    await cache.set("close_key", "value")
    await cache.close()


@pytest.mark.skip(reason="fakeredis does not support redis-py Lock acquire()")
async def test_cache_acquire_and_release_lock(redis_client):
    cache = Cache(redis_client)
    acquired = await cache.acquire_lock("lock:test", ttl=10)
    assert acquired is True
    await cache.release_lock("lock:test")


async def test_cache_set_with_different_types(redis_client):
    cache = Cache(redis_client)
    test_cases = [
        ("str_key", "hello"),
        ("int_key", 42),
        ("list_key", [1, 2, 3]),
        ("dict_key", {"nested": {"deep": True}}),
        ("bool_key", False),
        ("none_key", None),
    ]
    for key, value in test_cases:
        await cache.set(key, value)
        result = await cache.get(key)
        assert result == value, f"Failed for key={key}, value={value!r}"
