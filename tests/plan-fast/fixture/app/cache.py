from redis import Redis

from app import settings

redis_client = Redis.from_url(settings.REDIS_URL)


def cached(key, ttl, fn):
    hit = redis_client.get(key)
    if hit is not None:
        return hit
    value = fn()
    redis_client.setex(key, ttl, value)
    return value
