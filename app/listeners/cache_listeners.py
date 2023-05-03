# Author: Q
# Date:   2023-4-16
# Desc:   缓存监听器

from typing import Optional, Tuple, Callable
import aioredis
from sanic import Sanic
from app.conf import get_config

custom_config = get_config()


class CacheRedis:
    """缓存系统"""

    def __init__(self):
        self.redis = aioredis.from_url(
            url=custom_config.CUSTOM_REDIS_URL,
            password=custom_config.CUSTOM_REDIS_PSW,
            port=custom_config.CUSTOM_REDIS_PORT,
            db=custom_config.CUSTOM_REDIS_DB_ENUM.cache_db.value
        )

    async def _get_data(self, key: str) -> Optional[str]:
        """从缓存中读取"""
        return await self.redis.get(key)

    async def _set_data(self, key: str, data: str):
        """写入缓存"""
        await self.redis.set(key, data)

    async def del_cache(self, key: str):
        """删除缓存"""
        await self.redis.delete(key)

    async def _auto_cache(self, key: str):
        """
        自动存取缓存(生成器)
        先从缓存中读取数据, 读不到的数据再去sql中拿, 拿到后存入缓存中
        传入data则会从sql中更新数据到缓存中
        """
        data = yield await self._get_data(key)
        if data is not None:
            await self._set_data(key, data)

    async def auto_cache(self, key: str) -> Tuple[Optional[str], Callable]:
        """自动存取缓存(调用生成器)"""
        _cache_data = self._auto_cache(key)

        async def set_cache_data_inner(set_data: str):
            try:
                await _cache_data.asend(set_data)
            except StopAsyncIteration as e:
                pass

        return await anext(_cache_data), set_cache_data_inner

    async def close(self):
        """关闭redis连接池"""
        await self.redis.close()


def register_cache(app: Sanic):
    """创建缓存中间件"""

    @app.listener("before_server_start")
    async def init_cache(app: Sanic):
        app.ctx.cache_redis = CacheRedis()

    @app.listener("after_server_stop")
    async def close_cache(app: Sanic):
        await app.ctx.cache_redis.close()
