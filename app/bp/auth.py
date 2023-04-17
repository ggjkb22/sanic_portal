# Author: Q
# Date:   2023-4-8
# Desc:   用户认证测试蓝图
import asyncio

from sanic import Blueprint, Request, json
from sanic.views import HTTPMethodView
from app.template import jinja2_async_render
from app.tools.captcha import aget_captcha_base64

auth_bp = Blueprint("auth", url_prefix="/auth")


class LoginView(HTTPMethodView):
    """用户登录视图"""

    async def get(self, request: Request):
        # asyncio.to_thread 内部其实是执行 loop.run_in_executor(None,func)
        request.ctx.session["captcha_str"], bs64_str = await aget_captcha_base64()
        temp_ctx = {
            "request": request,
            "csrf_token": request.ctx.session["csrf_token"],
            "captcha_bs64": bs64_str,
        }
        return await jinja2_async_render("admin/login.html", temp_ctx)

    async def post(self, request: Request):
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

from app.tools.psw_bcrypt import *
from app.tools.psw_bcrypt.argon2_psw import *


class TestView(HTTPMethodView):
    """测试视图"""

    async def get(self, request: Request):
        arq_redis = request.app.ctx.arq_redis
        a = await arq_redis.enqueue_job("arq_hash_psw", "123456", _expires=request.app.config.RESPONSE_TIMEOUT)
        a_res = await a.result()
        res = await arq_redis.enqueue_job("arq_checkout_psw", "123456", a_res, _expires=request.app.config.RESPONSE_TIMEOUT)
        res = await res.result()
        # a = hash_psw("123456")
        # res = checkout_psw("123456", a)
        # a = argon2_hash_psw("123456")
        # res = argon2_checkout_psw(a, "123456")
        return json({"result": res})


auth_bp.add_route(TestView.as_view(), "/test", ctx_csrf=True, name="test")


class ATestView(HTTPMethodView):
    """异步测试视图"""

    async def get(self, request: Request):
        a = await ahash_psw("123456")
        res = await acheckout_psw("123456", a)
        # a = await aargon2_hash_psw("123456")
        # res = await aargon2_checkout_psw(a, "123456")
        return json({"result": res})


auth_bp.add_route(ATestView.as_view(), "/atest", ctx_csrf=True, name="atest")

from functools import partial


class APTestView(HTTPMethodView):
    """异步测试视图"""

    async def get(self, request: Request):
        hp = partial(hash_psw, "123456")
        a = await request.app.loop.run_in_executor(request.app.ctx.process_pool, hp)
        hpr = partial(checkout_psw, "123456", a)
        res = await request.app.loop.run_in_executor(request.app.ctx.process_pool, hpr)
        return json({"result": res})


auth_bp.add_route(APTestView.as_view(), "/aptest", ctx_csrf=True, name="aptest")
