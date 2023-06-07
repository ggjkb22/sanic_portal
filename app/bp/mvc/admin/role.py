# Author: Q
# Date:   2023-6-7
# Desc:   后台角色管理相关视图函数


from sanic import Request, json
from sanic.views import HTTPMethodView
from tortoise.transactions import in_transaction
from tortoise.expressions import Q
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.auth import Role, User, MenuPermission
from app.tools.state_check.menu_permission_check import hplus_menu_permission_check
from app.verify.form.admin.role import *


class RoleTableView(HTTPMethodView):
    """用户列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/role/role_table.html", temp_ctx)