# Author: Q
# Date:   2023-4-8
# Desc:   用户认证测试蓝图

import asyncio
from sanic import Blueprint, Request, json
from sanic.views import HTTPMethodView
from app.template import jinja2_async_render
from app.tools.captcha import get_captcha_base64

auth_bp = Blueprint("auth", url_prefix="/auth")


class LoginView(HTTPMethodView):

    async def get(self, request: Request):
        # asyncio.to_thread 内部其实是执行 loop.run_in_executor(None,func)
        coro = asyncio.to_thread(get_captcha_base64)
        request.ctx.session["captcha_str"], bs64_str = await asyncio.create_task(coro)
        temp_ctx = {
            "request": request,
            "csrf_token": request.ctx.session["csrf_token"],
            "captcha_bs64": bs64_str,
        }
        return await jinja2_async_render("admin/login.html", temp_ctx)

    async def post(self, request: Request):
        return json({"form": request.form, "json": request.json})


auth_bp.add_route(LoginView.as_view(), "/login", ctx_csrf=True, name="login")  # 针对类视图的csrf保护
