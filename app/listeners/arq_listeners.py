# Author: Q
# Date:   2023-4-16
# Desc:   arq监听器

from sanic import Sanic
from concurrent.futures import ThreadPoolExecutor
from arq import create_pool
from app.arq_tasks import arq_redis_settings


async def register_arq(app: Sanic):
    """创建arq的redis连接池"""
    app.ctx.arq_redis = await create_pool(arq_redis_settings)
    app.ctx.process_pool = ThreadPoolExecutor(max_workers=20)


