# Author: Q
# Date:   2023-3-17
# Desc:   用于sanic_session拓展的配置

import aioredis
from sanic import Sanic
from sanic_session import Session, AIORedisSessionInterface


def create_session_redis_pool(app: Sanic):
    """创建redis连接池,用于session读写
    同时将sanic_session插件注册到
    """
    # 创建连接池
    redis_pool = aioredis.from_url(
        url=app.config.CUSTOM_REDIS_URL,
        password=app.config.CUSTOM_REDIS_PSW,
        port=app.config.CUSTOM_REDIS_PORT,
        db=app.config.CUSTOM_REDIS_DB_ENUM.session_db.value
    )
    # 注册插件
    session = Session(app, interface=AIORedisSessionInterface(redis=redis_pool,
                                                              expiry=app.config.CUSTOM_EXPIRE_SECOND))
