# Author: Q
# Date:   2023-5.26
# Desc:   Miniui测试


from sanic import Blueprint, Request, json, redirect
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render
from app.orm.utils import t_queryset_serialize
from app.orm.models.auth.permission import MenuPermission


test_bp = Blueprint("test", url_prefix="/")


class TestView(HTTPMethodView):
    """Miniui测试视图"""
    async def get(self, request: Request):
        menu_permissions_cache = await MenuPermission.all().values("code", "name", "parent_id")
        print(menu_permissions_cache)
        temp_ctx = {
            "request": request
        }
        return await jinja2_async_render("miniui/test.html", ctx=temp_ctx)
    

# 注册路由
test_bp.add_route(TestView.as_view(), "/test", name="test")
