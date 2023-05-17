# Author: Q
# Date:   2023-5-15
# Desc:   后台角色相关视图函数

from sanic import Request, json, html
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.auth import Role, User
from app.orm.utils import t_queryset_serialize
from app.tools.state_check.menu_permission_check import menu_permission_check

__all__ = ("RoleTestView", "RoleTableView")


class RoleTestView(HTTPMethodView):
    """角色测试视图"""

    async def get(self, request: Request):
        return await jinja2_async_render("admin/role/role_test.html")


class RoleTableView(HTTPMethodView):
    """角色列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user = await login_check(request)
        current_user = await User.get_or_none(pk=current_user)
        allow = await menu_permission_check(current_user, request.name)
        if not allow:
            return html("<h1 style=\"font-size:20px; margin:10px;\">当前用户权限不足</h1>")
        roles = Role.all()
        role_total = await roles.count()
        res = await t_queryset_serialize(Role, roles, exclude=("users", "user_role_rel", "menu_permissions"))
        temp_ctx = {
            "request": request,
            "roles": res,
            "role_total": role_total,
        }
        return await jinja2_async_render("admin/role/role_table.html", temp_ctx)
