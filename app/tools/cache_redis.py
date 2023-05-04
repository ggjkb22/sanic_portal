# Author: Q
# Date:   2023-5-3
# Desc:   缓存便捷使用器

from typing import Optional, Tuple, Callable

class CacheRedis:
    """缓存系统"""

    def __init__(self, redis_connect_pool, auto_decode=True):
        self.auto_decode = auto_decode
        self.redis = redis_connect_pool

    async def _get_data(self, key: str) -> Optional[str]:
        """从缓存中读取"""
        res = await self.redis.get(key)
        if self.auto_decode and res is not None:
            res = res.decode()
        return res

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