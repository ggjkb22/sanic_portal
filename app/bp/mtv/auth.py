# Author: Q
# Date:   2023-4-8
# Desc:   用户认证测试蓝图
import asyncio

from sanic import Blueprint, Request, json
from sanic.views import HTTPMethodView
from app.template import jinja2_async_render
from app.tools.captcha import aget_captcha_base64
from app.tools.password.psw_bcrypt import *
from app.verify.auth import LoginForm

auth_bp = Blueprint("auth", url_prefix="/auth")


class LoginView(HTTPMethodView):
    """用户登录视图"""

    async def get_method_ctx(self, request: Request):
        request.ctx.session["captcha_str"], bs64_str = await aget_captcha_base64()
        temp_ctx = {
            "request": request,
            "csrf_token": request.ctx.session["csrf_token"],
            "captcha_bs64": bs64_str,
        }
        return temp_ctx

    async def get(self, request: Request):
        # asyncio.to_thread 内部其实是执行 loop.run_in_executor(None,func)
        temp_ctx = await self.get_method_ctx(request=request)
        return await jinja2_async_render("admin/login.html", temp_ctx)

    async def post(self, request: Request):
        res, data = LoginForm.validate_sanic_form(request.form)
        if not res:
            temp_ctx = await self.get_method_ctx(request=request)
            temp_ctx.update({"error": tuple(data.values())[0]})
            return await jinja2_async_render("admin/login.html", temp_ctx)
        return json({"form": request.form})


auth_bp.add_route(LoginView.as_view(), "/login", ctx_csrf=True, name="login")  # 针对类视图的csrf保护


class CaptchaView(HTTPMethodView):
    """验证码生成视图"""

    async def get(self, request: Request):
        request.ctx.session["captcha_str"], bs64_str = await aget_captcha_base64()
        result = {
            "code": 200,
            "message": "请求成功",
            "data": {
                "captcha_bs64": bs64_str,
            },
        }
        return json(result)


auth_bp.add_route(CaptchaView.as_view(), "/captcha", ctx_csrf=True, name="captcha")


# class TestView(HTTPMethodView):
#     """测试视图"""
#
#     async def get(self, request: Request):
#         a = hash_psw("12345")
#         res = checkout_psw("123456", a)
#         return json({"result": res})
#
#
# auth_bp.add_route(TestView.as_view(), "/test", ctx_csrf=True, name="test")
#
#
# class ATestView(HTTPMethodView):
#     """异步测试视图"""
#
#     async def get(self, request: Request):
#         a = await ahash_psw("12345")
#         res = await acheckout_psw("123456", a)
#         return json({"result": res})
#
#
# auth_bp.add_route(ATestView.as_view(), "/atest", ctx_csrf=True, name="atest")
