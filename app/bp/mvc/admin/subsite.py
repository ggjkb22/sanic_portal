# Author: Q
# Date:   2023-6-13
# Desc:   后台站点管理相关视图函数


from typing import Dict, Any, List, Union, Tuple
from sanic import Request
from sanic.views import HTTPMethodView
from tortoise.transactions import in_transaction
from app.orm.models.auth import User
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.tools.state_check.menu_permission_check import hplus_menu_permission_check


__all__ = ("SubSiteTableView",)


class SubSiteTableView(HTTPMethodView):
    """子站列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/subsite/subsite_table.html", temp_ctx)
