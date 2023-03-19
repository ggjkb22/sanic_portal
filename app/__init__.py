# Author: Q
# Date:   2023-3-17
# Desc:   App文件,用于Sanic实例的初始化与配置

from sanic import Sanic, Request
from sanic.response import text
from .conf import get_config
from .middles import register_middles
from .middles.orm_session_middle import coroutine_session_ctx

# 获取定制的配置
custom_config = get_config()

# 初始化 Sanic 实例
app = Sanic(name="Sanic_Portal",config=custom_config)

# 注册中间件
register_middles(app)

@app.route("/",methods=["GET"])
async def hello(request: Request):
    return text("你好 世界!")