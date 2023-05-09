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
from app.tools.state_check.login_state import logout_check, login_check
from app.conf import LoginFieldLockPolicy
from app.orm.models.system import SystemSetting

auth_bp = Blueprint("auth", url_prefix="/auth")


class LoginView(HTTPMethodView):
    """用户登录视图"""

    async def _get_method_ctx(self, request: Request) -> Dict[str, Any]:
        """获取共同的模板上下文"""
        # 生成验证码,并将验证码答案与session绑定
        request.ctx.session["captcha_str"], bs64_str = await aget_captcha_base64()
        temp_ctx = {
            "request": request,
            "captcha_bs64": bs64_str,
        }
        return temp_ctx

    async def get(self, request: Request):
        """获取登录表单页面"""
        # 登出状态检查
        await logout_check(request)
        temp_ctx = await self._get_method_ctx(request=request)
        response = await jinja2_async_render("admin/login.html", temp_ctx)
        # 生成并向session中注入csrf_token
        response = generate_csrf_token(request, response)
        return response

    async def post(self, request: Request):
        """验证登录表单"""
        # 登出状态检查
        await logout_check(request)
        # 验证表单
        res, data = LoginForm.validate_sanic_form(request)
        if not res or data.captcha.lower() != request.ctx.session["captcha_str"].lower():
            temp_ctx = await self._get_method_ctx(request=request)
            error_msg = tuple(data.values())[0] if not res else "验证码错误"
            temp_ctx.update({"error": error_msg, "username": request.form.get("username"),
                             "password": request.form.get("password")})
            return await jinja2_async_render("admin/login.html", temp_ctx)
        else:
            user = await User.get_or_none(username=data.username)
            if user is None or not (await user.check_psw(data.password)):
                # 用户登录失败锁定
                # 从缓存或sql中获取系统配置
                system_settings = await SystemSetting.auto_get_settings()
                lock_policy = system_settings.get("login_failed_lock_policy")
                if lock_policy != LoginFieldLockPolicy.no_lock.value:
                    # 如果策略开启,再去获取缓存对象等
                    lock_number = system_settings.get("login_failed_lock_number")
                    lock_max_age = system_settings.get("login_failed_lock_max_age")
                    cache_redis = request.app.ctx.cache_redis
                    if request.app.config.CUSTOM_PROXIES_ENABLE:
                        req_ip = request.remote_addr
                    else:
                        req_ip = request.ip
                    if lock_policy == LoginFieldLockPolicy.lock_ip_user.value:
                        # 锁定ip和用户名的策略
                        await cache_redis.auto_cache(f"{req_ip}_{data.username}_lock_number")
                        print("锁定策略未开启")
                temp_ctx = await self._get_method_ctx(request=request)
                temp_ctx.update({"error": f"用户名或密码错误", "username": data.username, "password": data.password})
                return await jinja2_async_render("admin/login.html", temp_ctx)
            else:
                # 如果账号密码验证成功,则将当前用户ID写入session
                request.ctx.session[request.app.config.CUSTOM_SESSION_CURRENT_USER] = user.pk
                return redirect(request.url_for("admin.index"))


class LogoutView(HTTPMethodView):
    """用户登出视图"""

    async def get(self, request: Request):
        # 登录状态验证
        await login_check(request)
        # 删除session中的current_user
        del request.ctx.session[request.app.config.CUSTOM_SESSION_CURRENT_USER]
        return redirect(request.url_for(request.app.config.CUSTOM_MTV_LOGIN_POINT))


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


# 注册路由
auth_bp.add_route(LoginView.as_view(), "/login", name="login")
auth_bp.add_route(LogoutView.as_view(), "/logout", name="logout")
auth_bp.add_route(CaptchaView.as_view(), "/captcha", name="captcha")
