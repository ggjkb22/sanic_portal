# Author: Q
# Date:   2023-5-15
# Desc:   后台角色相关视图函数

from sanic import Request
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render


__all__ = ("RoleTestView", )

class RoleTestView(HTTPMethodView):
    """角色测试视图"""
    async def get(self, request: Request):
        return await jinja2_async_render("admin/role/role_test.html")