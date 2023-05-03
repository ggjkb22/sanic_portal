# Author: Q
# Date:   2023-3-17
# Desc:   用于sanic_session拓展的配置

import aioredis
from typing import Union
from sanic import Sanic, Blueprint
from sanic.blueprint_group import BlueprintGroup
from sanic_session import Session, AIORedisSessionInterface, InMemorySessionInterface
from app.conf import get_config
from app.tools.cache_redis import CacheRedis


custom_config = get_config()


class CustomSession(Session):
    """
    改写Session类使其可以兼容mtv csrf代码
    主要改写部分为最后注册中间件部分的代码
    """

    def init_app(self, app: Union[Sanic, Blueprint], interface):
        self.interface = interface or InMemorySessionInterface()
        if not hasattr(app.ctx, "extensions"):
            app.ctx.extensions = {}

        app.ctx.extensions[self.interface.session_name] = self  # session_name defaults to 'session'

        @app.middleware("request")
        async def add_session_to_request(request):
            """Before each request initialize a session
            using the client's request."""
            await self.interface.open(request)

        @app.middleware("response")
        async def save_session(request, response):
            """After each request save the session, pass
            the response to set client cookies.
            """
            await self.interface.save(request, response)

        # app.register_middleware(add_session_to_request, "request")
        # app.register_middleware(save_session, "response")


class CustomAIORedisSessionInterface(AIORedisSessionInterface):
    """
    改写AIORedisSessionInterface类使其支持动态修改Session到期时间
    主要改写部分为_set_value方法
    """
    def __init__(self, redis, domain: str = None, expiry: int = 2592000, httponly: bool = True, cookie_name: str = "session", prefix: str = "session:", sessioncookie: bool = False, samesite: str = None, session_name: str = "session", secure: bool = False):
        super().__init__(redis, domain, expiry, httponly, cookie_name, prefix, sessioncookie, samesite, session_name, secure)
        self.cache_redis = CacheRedis(redis)
        
    async def _set_value(self, key, data):
        # 缓存测试
        change_cache_data, change_set_cache = await self.cache_redis.auto_cache("custom_sanic_session_max_age_need_change")
        if change_cache_data is None:
            await change_set_cache()
        cache_data, set_cache = await self.cache_redis.auto_cache("custom_sanic_session_max_age")
        if cache_data is None:

            await set_cache("this is a test!")
        await self.redis.setex(key, self.expiry, data)


def register_session_extends(app: Union[Sanic, Blueprint, BlueprintGroup]):
    """注册sanic_session拓展(由sanic作者编写)
    创建redis连接池,用于session读写,同时将sanic_session插件注册到应用中
    """
    # 创建连接池
    redis_pool = aioredis.from_url(
        url=custom_config.CUSTOM_REDIS_URL,
        password=custom_config.CUSTOM_REDIS_PSW,
        port=custom_config.CUSTOM_REDIS_PORT,
        db=custom_config.CUSTOM_REDIS_DB_ENUM.session_db.value
    )
    # 注册插件
    # 对蓝图组注册插件时，需要逐个注册
    if isinstance(app, BlueprintGroup):
        for bp in app.blueprints:
            CustomSession(bp, interface=CustomAIORedisSessionInterface(redis=redis_pool))
    else:
        CustomSession(app, interface=CustomAIORedisSessionInterface(redis=redis_pool))
