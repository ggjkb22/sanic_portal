# Author: Q
# Date:   2023-4-8
# Desc:   后台视图函数


from sanic import Request, json
from sanic.views import HTTPMethodView
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.auth import User
from app.orm import t_queryset_serialize
from app.verify.form.admin import UserAddForm
from app.tools.csrf_protect import generate_csrf_token


class UserTableView(HTTPMethodView):
    """用户列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        await login_check(request)
        users = User.all()
        user_total = await users.count()
        res = await t_queryset_serialize(User, users, exclude=("hashed_psw",))
        temp_ctx = {
            "request": request,
            "users": res,
            "user_total": user_total,
        }
        return await jinja2_async_render("admin/parts/user_table.html", temp_ctx)

    async def post(self, request: Request):
        return await self.get(request)


class UserAddView(HTTPMethodView):
    """添加用户视图"""
    def __init__(self):
        self.res_json = {
            "statusCode": "200",
            "message": "操作成功",
            "navTabId": "admin_user_table",
            "reloadMethod": "get",
            "rel": "",
            "callbackType": "closeCurrent",
            "forwardUrl": "",
            "confirmMsg": ""
        }

    async def get(self, request: Request):
        # 登录状态验证
        await login_check(request)
        # 生成csrf_token
        csrf_token = generate_csrf_token(request)
        temp_ctx = {
            "request": request,
            "csrf_token": csrf_token,
        }
        return await jinja2_async_render("admin/parts/user_add_form.html", temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        await login_check(request)
        # 验证表单
        success, data = UserAddForm.validate_sanic_form(request)
        self.res_json["statusCode"] = "300"
        self.res_json["message"] = "表单验证失败"
        self.res_json["confirmMsg"] = "测试错误"
        # if not success:
        #     error_msg = tuple(data.values())[0]
        #     self.res_json["statusCode"] = 300
        #     self.res_json["message"] = "表单验证失败"
        #     self.res_json["confirmMsg"] = error_msg
        return json(self.res_json)

        # user = User(username="qrj", description="测试管理员")
        # await user.set_psw("hello_qrj")
        # await user.save()
