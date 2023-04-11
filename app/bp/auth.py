# Author: Q
# Date:   2023-4-8
# Desc:   用户认证测试蓝图

from sanic import Blueprint, Request, json
from sanic.views import HTTPMethodView
from app.template import jinja2_async_render

auth_bp = Blueprint("auth", url_prefix="/auth")

class LoginView(HTTPMethodView):

    async def get(self, request: Request):
        temp_ctx = {
            "request": request,
            "csrf_token": request.ctx.session["csrf_token"]
        }
        return await jinja2_async_render("admin/login.html", temp_ctx)

    async def post(self, request: Request):
        return json({"form": request.form, "json": request.json})
        

auth_bp.add_route(LoginView.as_view(), "/login", ctx_csrf=True, name="login")  # 针对类视图的csrf保护