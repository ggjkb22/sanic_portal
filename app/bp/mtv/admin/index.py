# Author: Q
# Date:   2023-4-8
# Desc:   后台管理首页路由

from sanic import Request, redirect
from sanic.views import HTTPMethodView
from app.orm import t_instance_serialize
from app.orm.models.auth import User
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check


class AdminIndexView(HTTPMethodView):
    """管理界面首页视图"""

    async def get(self, request: Request):
        # 登录状态验证
        c_bool, res = await login_check(request)
        if not c_bool:
            return res
        user = await User.get_or_none(pk=res)
        res = await t_instance_serialize(User, user, exclude=("hashed_psw",), return_type="dict")
        temp_ctx = {
            "request": request,
            "user": res,
        }
        return await jinja2_async_render("admin/index.html", temp_ctx)
