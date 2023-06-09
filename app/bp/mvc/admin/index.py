# Author: Q
# Date:   2023-5.26
# Desc:   后台首页相关视图函数

from datetime import datetime
from sanic.views import HTTPMethodView
from sanic.request import Request
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.auth import User
from app.tools.state_check.menu_permission_check import hplus_menu_permission_check

__all__ = ("AdminSelectIndexView", "AdminAmIndexView", "AdminAmIndexWelcomeView")


class AdminSelectIndexView(HTTPMethodView):
    """子站管理选择界面视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 获取当前登录用户的权限, 用于控制前端菜单的显示
        current_user = await User.get_or_none(pk=current_user_id)
        menu_permissions = await current_user.auto_get_menu_permissions()
        # 判断是否有全站管理权限
        have_all_site_manager_permission = False
        if "/mvc/admin/am/index" in menu_permissions:
            have_all_site_manager_permission = True
        temp_ctx = {
            "request": request,
            "user": current_user,
            "have_all_site_manager_permission": have_all_site_manager_permission
        }
        return await jinja2_async_render("hplus/admin/index/select_manager_index.html", ctx=temp_ctx)


class AdminAmIndexView(HTTPMethodView):
    """管理界面全站管理首页视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 获取当前登录用户的权限, 用于控制前端菜单的显示
        menu_permissions = await current_user.auto_get_menu_permissions()
        temp_ctx = {
            "request": request,
            "user": current_user,
            "menu_permissions": menu_permissions,
        }
        return await jinja2_async_render("hplus/admin/index/all_site_manager/index.html", ctx=temp_ctx)


class AdminAmIndexWelcomeView(HTTPMethodView):
    """管理界面首页全站管理介绍页面视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, "/mvc/admin/am/index")
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/index/all_site_manager/welcome.html", ctx=temp_ctx)
