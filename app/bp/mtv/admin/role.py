# Author: Q
# Date:   2023-5-15
# Desc:   后台角色相关视图函数

from sanic import Request
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.auth import Role
from app.orm.utils import t_queryset_serialize

__all__ = ("RoleTestView", "RoleTableView")


class RoleTestView(HTTPMethodView):
    """角色测试视图"""

    async def get(self, request: Request):
        return await jinja2_async_render("admin/role/role_test.html")


class RoleTableView(HTTPMethodView):
    """角色列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        await login_check(request)
        roles = Role.all()
        role_total = await roles.count()
        res = await t_queryset_serialize(Role, roles, exclude=("users", "user_role_rel", "menu_permissions"))
        temp_ctx = {
            "request": request,
            "roles": res,
            "role_total": role_total,
        }
        return await jinja2_async_render("admin/role/role_table.html", temp_ctx)
