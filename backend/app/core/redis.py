"""
Redis连接配置
"""
import redis.asyncio as redis
from typing import Optional

from app.core.config import settings

# Redis连接池
redis_pool: Optional[redis.ConnectionPool] = None


async def init_redis() -> None:
    """初始化Redis连接池"""
    global redis_pool
    redis_pool = redis.ConnectionPool.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
        max_connections=20
    )


async def get_redis() -> redis.Redis:
    """获取Redis连接"""
    if redis_pool is None:
        await init_redis()
    return redis.Redis(connection_pool=redis_pool)


async def close_redis() -> None:
    """关闭Redis连接池"""
    global redis_pool
    if redis_pool:
        await redis_pool.disconnect()
        redis_pool = None