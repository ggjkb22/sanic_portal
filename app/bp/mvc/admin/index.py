# Author: Q
# Date:   2023-5.26
# Desc:   后台首页相关视图函数

from sanic.views import HTTPMethodView
from sanic.request import Request
from app.orm.models.auth.permission import MenuPermission
from app.tools.template import jinja2_async_render

__all__ = ("AdminIndexView",)


class AdminIndexView(HTTPMethodView):
    """管理界面首页视图"""

    async def get(self, request: Request):
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/index.html", ctx=temp_ctx)
