# Author: Q
# Date:   2023-5.26
# Desc:   后台首页相关视图函数

from datetime import datetime
from sanic.views import HTTPMethodView
from sanic.request import Request
from sanic import redirect
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.auth import User


__all__ = ("AdminIndexView", "AdminIndexWelcomeView")


class AdminIndexView(HTTPMethodView):
    """管理界面首页视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user = await login_check(request)
        user = await User.get_or_none(pk=current_user)
        if user is None:
            return redirect(request.url_for("auth.logout"))
        # 获取当前登录用户的权限, 用于控制前端菜单的显示
        menu_permissions = await user.auto_get_menu_permissions()
        temp_ctx = {
            "request": request,
            "user": user,
            "menu_permissions": menu_permissions,
        }
        return await jinja2_async_render("hplus/admin/index.html", ctx=temp_ctx)


class AdminIndexWelcomeView(HTTPMethodView):
    """管理界面首页介绍页面视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user = await login_check(request)
        user = await User.get_or_none(pk=current_user)
        if user is None:
            return redirect(request.url_for("auth.logout"))
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/welcome.html", ctx=temp_ctx)