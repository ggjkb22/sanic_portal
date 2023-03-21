# Author: Q
# Date:   2023-3-17
# Desc:   App文件,用于Sanic实例的初始化与配置

from sanic import Sanic, Request
from sanic.response import text, redirect, json
from .conf import get_config
from .middles import register_middles
from .listeners import register_listener
from .template import get_async_jinja2_decorate
from .middles.orm_session_middle import coroutine_session_ctx
from .extends import register_extends


# 获取定制的配置
custom_config = get_config()

# 初始化 Sanic 实例
app = Sanic(name="Sanic_Portal",config=custom_config)

# 注册监听器
register_listener(app)
# 注册第三方拓展
register_extends(app)
# 注册中间件
register_middles(app)

# 初始化异步模板装饰器
async_jinja2 = get_async_jinja2_decorate()


@app.route("/",methods=["GET"])
@async_jinja2.template("aaa/aaa.html")
async def hello(request: Request):
    request.ctx.session["test"] = "这是个测试!"
    request.ctx.session["test2"] = {"www":213,"eee":213,"eer":"qwesa你哈送到"}
    temp_context = {
        "test": "你好世界!",
        "hello": "这是我的第一个sanic async jinja2 页面",
        "aaa": request.ctx.__dict__,
        "www": request.ctx.session.get("test"),
        "www2": request.ctx.session.get("test2")
    }
    return temp_context


@app.route("/test",methods=["GET"])
@async_jinja2.template("test/bbb.html")
async def www(request: Request):
    temp_context = {
        "aaa": request.ctx.session.get("test2")
    }
    return temp_context


@app.route("/clear", methods=["GET"])
async def cccc(request: Request):
    for i in list(request.ctx.session):
        del request.ctx.session[i]
    return redirect(request.app.url_for("www"))

@app.route("/aaa", methods=["GET"])
async def aaaa(request: Request):
    result = {
        "app_url_for": request.app.url_for("www"),
        "req_url_for": request.url_for("www")
    }
    return json(result)