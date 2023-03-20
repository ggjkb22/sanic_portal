# Author: Q
# Date:   2023-3-17
# Desc:   App文件,用于Sanic实例的初始化与配置

from sanic import Sanic, Request
from sanic.response import text
from .conf import get_config
from .middles import register_middles
from .listeners import register_listener
from .template.jinja2_async_warp import AsyncJinja2
from .middles.orm_session_middle import coroutine_session_ctx


# 获取定制的配置
custom_config = get_config()

# 初始化 Sanic 实例
app = Sanic(name="Sanic_Portal",config=custom_config)

# 初始化异步模板装饰器
async_jinja2 = AsyncJinja2()

# 注册监听器
register_listener(app)
# 注册中间件
register_middles(app)


@app.route("/",methods=["GET"])
@async_jinja2.template("aaa/aaa.html")
async def hello(request: Request):
    temp_context = {
        "test": "你好世界!",
        "hello": "这是我的第一个sanic async jinja2 页面"
    }
    return temp_context