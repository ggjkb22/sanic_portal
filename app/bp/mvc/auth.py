# Author: Q
# Date:   2023-5-30
# Desc:   用户认证蓝图

from typing import Dict, Any
from datetime import datetime
from sanic import Blueprint, Request, json, redirect
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render
from app.tools.captcha import aget_captcha_base64
from app.tools.csrf_protect import generate_csrf_token
from app.verify.form.auth import LoginForm
from app.orm.models.auth import User
from app.tools.state_check.login_state import logout_check, login_check
from app.tools.state_check.login_failed_lock import LoginFailedLock
from app.orm.models.system import SystemSetting


auth_bp = Blueprint("auth", url_prefix="/auth")


class LoginView(HTTPMethodView):
    """用户登录视图"""
    def __init__(self):
        self.res_json = {
            "status_code": 200,
        }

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
        response = await jinja2_async_render("hplus/admin/login.html", temp_ctx)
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
            error_msg = tuple(data.values())[0] if not res else "验证码错误"
            self.res_json.update({"status_code": 406, "errors": error_msg})
            return json(self.res_json)
        else:
            # 用户登录失败锁定验证
            login_failed = await LoginFailedLock.auto_init(request, data.username)
            if login_failed:
                # 如果已开启锁定策略, 则进行锁定验证
                has_lock, err_msg = await login_failed.validate_lock()
                if has_lock:
                    # 如果已被锁定, 则返回错误信息
                    self.res_json.update({"status_code": 406, "errors": err_msg})
                    return json(self.res_json)
            user = await User.get_or_none(username=data.username)
            if user is None or not (await user.check_psw(data.password)):
                # 用户登录失败锁定缓存更新
                if login_failed:
                    # 如果已开启锁定策略, 则进行锁定验证缓存更新
                    lock_msg = await login_failed.update_lock_num()
                    self.res_json.update({"errors": "用户名或密码错误，" + lock_msg, "status_code": 406})
                else:
                    self.res_json.update({"errors": "用户名或密码错误", "status_code": 406})
                return json(self.res_json)
            else:
                # 如果用户不可用则不允许登录
                if not user.can_use:
                    self.res_json.update({"status_code": 406, "errors": "该用户已被禁用，请联系管理员启用"})
                    return json(self.res_json)
                # 检查密码是否过期
                psw_expired = False
                settings = await SystemSetting.auto_get_settings()
                if settings["psw_change_max_age_enable"]:
                    psw_used = datetime.now() - user.psw_last_modified_datetime.replace(tzinfo=None)
                    if psw_used.days >= settings["psw_change_max_age"]:
                        psw_expired = True
                if psw_expired:
                    # 向Session中写入密码过期的当前用户id, 用于安全指定用户
                    request.ctx.session[request.app.config.CUSTOM_SESSION_PSW_EXPIRED] = user.pk
                    self.res_json["status_code"] = 302
                    self.res_json["psw_expired"] = True
                    self.res_json["url"] = request.url_for("admin.select_index")
                    return json(self.res_json)
                # 如果账号密码验证成功,则将当前用户ID写入session
                request.ctx.session[request.app.config.CUSTOM_SESSION_CURRENT_USER] = user.pk
                # 用户登录失败锁定缓存更新
                if login_failed:
                    await login_failed.delete_lock_num()
                real_ip = request.remote_addr if request.remote_addr else request.ip
                user.last_login_ip = real_ip
                user.last_login_dt = datetime.now()
                await user.save()
                self.res_json["url"] = request.url_for("admin.select_index")
                return json(self.res_json)


class LogoutView(HTTPMethodView):
    """用户登出视图"""

    async def get(self, request: Request):
        # 登录状态验证
        await login_check(request)
        # 删除session中的current_user
        del request.ctx.session[request.app.config.CUSTOM_SESSION_CURRENT_USER]
        return redirect(request.url_for(request.app.config.CUSTOM_MVC_LOGIN_POINT))


class CaptchaView(HTTPMethodView):
    """验证码生成视图"""

    async def get(self, request: Request):
        request.ctx.session["captcha_str"], bs64_str = await aget_captcha_base64()
        result = {
            "status_code": 200,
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

