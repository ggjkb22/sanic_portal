# Author: Q
# Date:   2023-4-8
# Desc:   用户认证蓝图

from typing import Dict, Any
from sanic import Blueprint, Request, json, redirect
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render
from app.tools.captcha import aget_captcha_base64
from app.tools.csrf_protect import generate_csrf_token
from app.verify.form.auth import LoginForm
from app.orm.models.auth import User

auth_bp = Blueprint("auth", url_prefix="/auth")


class LoginView(HTTPMethodView):
    """用户登录视图"""

    async def _get_method_ctx(self, request: Request) -> Dict[str, Any]:
        """获取共同的模板上下文"""
        # 生成并向session中注入csrf_token
        csrf_token = generate_csrf_token(request)
        # 生成验证码,并将验证码答案与session绑定
        request.ctx.session["captcha_str"], bs64_str = await aget_captcha_base64()
        temp_ctx = {
            "request": request,
            "csrf_token": csrf_token,
            "captcha_bs64": bs64_str,
        }
        return temp_ctx

    async def get(self, request: Request):
        """获取登录表单页面"""
        if request.ctx.session.get("current_user") is not None:
            return redirect(request.url_for("admin.index"))
        temp_ctx = await self._get_method_ctx(request=request)
        return await jinja2_async_render("admin/login.html", temp_ctx)

    async def post(self, request: Request):
        """验证登录表单"""
        if request.ctx.session.get("current_user") is not None:
            return redirect(request.url_for("admin.index"))
        res, data = LoginForm.validate_sanic_form(request)
        if not res or data.captcha.lower() != request.ctx.session["captcha_str"].lower():
            temp_ctx = await self._get_method_ctx(request=request)
            error_msg = tuple(data.values())[0] if not res else "验证码错误"
            temp_ctx.update({"error": error_msg})
            return await jinja2_async_render("admin/login.html", temp_ctx)
        else:
            user = await User.get_or_none(username=data.username)
            if user is None or not (await user.check_psw(data.password)):
                temp_ctx = await self._get_method_ctx(request=request)
                temp_ctx.update({"error": "用户名或密码错误"})
                return await jinja2_async_render("admin/login.html", temp_ctx)
            else:
                # 如果账号密码验证成功,则将当前用户ID写入session
                request.ctx.session["current_user"] = user.pk
                return redirect(request.url_for("admin.index"))


auth_bp.add_route(LoginView.as_view(), "/login", name="login")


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


auth_bp.add_route(CaptchaView.as_view(), "/captcha", name="captcha")
