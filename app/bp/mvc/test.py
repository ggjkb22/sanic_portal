# Author: Q
# Date:   2023-5.26
# Desc:   Miniui测试


from sanic import Blueprint, Request, json, redirect
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render


test_bp = Blueprint("test", url_prefix="/")


class TestView(HTTPMethodView):
    """Miniui测试视图"""
    async def get(self, request: Request):
        temp_ctx = {
            "request": request
        }
        return await jinja2_async_render("miniui/test.html", ctx=temp_ctx)
    

# 注册路由
test_bp.add_route(TestView.as_view(), "/test", name="test")
