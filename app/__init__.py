# Author: Q
# Date:   2023-3-17
# Desc:   App文件,用于Sanic实例的初始化与配置

from sanic import Sanic
from .conf import get_config
from .middles import register_middles
from .listeners import register_listener
from .template import get_async_jinja2, jinja2_async_render
from .extends import create_session_redis_pool
from .route import register_static_route
from .exception import register_error_handler
from .verify.test import TestForm

# 获取定制的配置
custom_config = get_config()

# 初始化 Sanic 实例
app = Sanic(name="Sanic_Portal", config=custom_config)

# 注册错误处理函数
register_error_handler(app)
# 将sanic_session注册到应用中(存储使用redis)
# 这个注册必须要在csrf中间件之前执行,因为csrf依赖于sanic_session
create_session_redis_pool(app)
# 注册监听器
register_listener(app)
# 注册中间件
register_middles(app)
# 注册静态文件路由
register_static_route(app)

# 初始化异步模板装饰器
async_jinja2 = get_async_jinja2()

# 测试路由部分(以下需删除)
from sanic.request import Request
from sanic.views import HTTPMethodView
from sanic.response import text, redirect, json


# 类视图测试
class TestView(HTTPMethodView):

    async def get(self, request: Request):
        temp_context = {
            "request": request,
            "csrf": request.ctx.session["csrf_token"]
        }
        return await jinja2_async_render("test/bbb.html", temp_context)

    async def post(self, request: Request):
        return json(request.form)


app.add_route(TestView.as_view(), "/cls-test", ctx_csrf=True, name="cls_test")  # 针对类视图的csrf保护


class TestFormView(HTTPMethodView):

    async def get(self, request: Request):
        temp_ctx = {
            "request": request,
            "csrf": request.ctx.session["csrf_token"]
        }
        return await jinja2_async_render("aaa/test.html", temp_ctx)

    async def post(self, request: Request):
        # form_obj = {
        #     "username": request.form.get("username"),
        #     "password": request.form.get("password"),
        #     "email": request.form.get("email"),
        #     "tests": request.form.getlist("tests"),
        #     "date": request.form.getlist("date"),
        # }
        # result = TestForm(**form_obj)
        # return json(result.json())
        from pydantic import ValidationError
        # from copy import deepcopy
        # form = deepcopy(request.form)
        # try:
        #     result = TestForm(**form)
        # except ValidationError as e:
        #     for err in e.errors():
        #         if err["type"].startswith("type_error"):
        #             form[err["loc"][0]] = request.form.get(err["loc"][0])
        #     try:
        #         result = TestForm(**form)
        #     except ValidationError as e:
        #         return json(e.json(), status=500)
        #     else:
        #         return json(result.json(exclude_none=True))
        # else:
        #     return json(result.json(exclude_none=True))
        result = TestForm.parse_sanic_form(request.form)
        return json(result.json())


app.add_route(TestFormView.as_view(), "/form-test", ctx_csrf=True, name="form_test")  # 针对类视图的csrf保护


# 普通视图测试
@app.route("/test", methods=["GET"], ctx_csrf=True)  # 针对普通视图的csrf保护
@async_jinja2.template("test/bbb.html")  # 普通视图异步模板装饰器
async def www(request: Request):
    temp_context = {
        "request": request,
        "csrf": request.ctx.session["csrf_token"]
    }
    return temp_context


@app.route("/test", methods=["POST"], ctx_csrf=True)
async def www_post(request: Request):
    return json(request.form)
