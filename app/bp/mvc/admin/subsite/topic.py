# Author: Q
# Date:   2023-6-24
# Desc:   后台站点栏目管理相关视图函数


from sanic import Request
from sanic.views import HTTPMethodView
from sanic.response import ResponseStream
from sanic.exceptions import NotFound
from tortoise.expressions import Q
from tortoise.transactions import in_transaction
from app.orm.models.auth import User
from app.orm.models.cms import SubSite
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.tools.state_check.permission_check import hplus_menu_permission_check

__all__ = ("TopicTableView", )


class TopicTableView(HTTPMethodView):
    """栏目列表视图"""

    async def get(self, request: Request, prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # 检查站点是否存在
        subsite = await SubSite.get_or_none(prefix_path=prefix)
        if subsite is None:
            raise NotFound("未找到该站点")
        await hplus_menu_permission_check(current_user, f"/mvc/admin/{subsite.prefix_path}/topic/table")
        temp_ctx = {
            "request": request,
            "subsite": subsite,
        }
        return await jinja2_async_render("hplus/admin/subsite/topic/topic_table.html", temp_ctx)


    

