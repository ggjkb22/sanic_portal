# Author: Q
# Date:   2023-5.26
# Desc:   Miniui测试


from sanic import Blueprint, Request, json, redirect
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render
from app.orm.utils import t_queryset_serialize
from app.orm.models.auth.permission import MenuPermission
from app.orm.models.system import SystemSetting


test_bp = Blueprint("test", url_prefix="/")


class TestView(HTTPMethodView):
    """UI框架测试视图"""
    async def get(self, request: Request):
        menu_permissions_cache = await MenuPermission.all().values("code", "name", "parent_id")
        print(menu_permissions_cache)
        temp_ctx = {
            "request": request
        }
        return await jinja2_async_render("hplus/test.html", ctx=temp_ctx)
    

class TestFormView(HTTPMethodView):
    """表单测试"""
    async def get(self, request: Request):
        settings = await SystemSetting.get_or_init_settings_sql()
        temp_ctx = {
            "request": request,
            "settings": settings,
        }
        return await jinja2_async_render("hplus/settings_form.html", ctx=temp_ctx)
    
    async def post(self, request: Request):
        print(request.form)
        return json({"status": 200})
    

# 注册路由
test_bp.add_route(TestView.as_view(), "/test", name="test")
test_bp.add_route(TestFormView.as_view(), "/settings-form", name="settings_form")