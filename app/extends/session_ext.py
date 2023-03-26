# Author: Q
# Date:   2023-3-17
# Desc:   用于sanic_session拓展的配置

import aioredis
from sanic import Sanic
from sanic_session import Session, AIORedisSessionInterface, InMemorySessionInterface


class CustomSession(Session):
    """改写Session类使其可以兼容mtv csrf代码
    主要改写部分为最后注册中间件部分的代码
    """

    def init_app(self, app, interface):
        self.interface = interface or InMemorySessionInterface()
        if not hasattr(app.ctx, "extensions"):
            app.ctx.extensions = {}

        app.ctx.extensions[self.interface.session_name] = self  # session_name defaults to 'session'

        async def add_session_to_request(request):
            """Before each request initialize a session
            using the client's request."""
            await self.interface.open(request)

        async def save_session(request, response):
            """After each request save the session, pass
            the response to set client cookies.
            """
            await self.interface.save(request, response)

        # 以下为改写部分的代码
        app.register_middleware(add_session_to_request, "request")
        app.register_middleware(save_session, "response")


def create_session_redis_pool(app: Sanic):
    """创建redis连接池,用于session读写
    同时将sanic_session插件注册到应用中
    """
    # 创建连接池
    redis_pool = aioredis.from_url(
        url=app.config.CUSTOM_REDIS_URL,
        password=app.config.CUSTOM_REDIS_PSW,
        port=app.config.CUSTOM_REDIS_PORT,
        db=app.config.CUSTOM_REDIS_DB_ENUM.session_db.value
    )
    # 注册插件
    session = CustomSession(app, interface=AIORedisSessionInterface(redis=redis_pool,
                                                                    expiry=app.config.CUSTOM_EXPIRE_SECOND))
