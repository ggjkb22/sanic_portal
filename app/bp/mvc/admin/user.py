# Author: Q
# Date:   2023-5-26
# Desc:   后台用户管理相关视图函数

import orjson
from sanic import Request, json, html
from sanic.views import HTTPMethodView
from tortoise.exceptions import FieldError
from app.tools.template import jinja2_async_render
from app.orm.models.system import SystemSetting
from app.orm.models.auth.user import User
from app.verify.form.admin import *
from app.tools.state_check.menu_permission_check import hplus_menu_permission_check
from app.tools.state_check.login_state import login_check

__all__ = ("UserPswExpiredView", "UserTableView", "UsersDataView")


class UserTableView(HTTPMethodView):
    """用户列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/user/user_table.html", temp_ctx)


class UsersDataView(HTTPMethodView):
    """用户数据视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # await hplus_menu_permission_check(current_user, request.name)
        offset: str = request.args.get("offset")
        offset = int(offset) if offset.isdigit() and int(offset) >= 0 else 0
        limit: str = request.args.get("limit")
        limit = int(limit) if limit.isdigit() and int(limit) > 0 else 15
        order = "" if request.args.get("order") == "asc" else "-"
        sort = request.args.get("sort")
        values = ["id", "username", "description", "can_use","psw_last_modified_datetime",
                "last_login_ip", "last_login_dt","create_datetime", "info_last_modified_datetime"]
        try:
            users = await User.all().offset(offset).limit(limit).order_by(f"{order}{sort}").values(*values)
        except FieldError:
            users = await User.all().offset(offset).limit(limit).values(*values)
        user_total = await User.all().count()
        res_json = {
            "rows": users,
            "total": user_total,
        }
        return json(res_json, dumps=orjson.dumps)


class UserPswExpiredView(HTTPMethodView):
    """用户密码过期视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
        }

    async def get(self, request: Request):
        psw_expired_user_id = request.ctx.session.get(request.app.config.CUSTOM_SESSION_PSW_EXPIRED)
        user = await User.get_or_none(pk=psw_expired_user_id)
        if user is None:
            return html(f"<div>未指定用户</div>")
        settings = await SystemSetting.auto_get_settings()
        temp_etx = {
            "request": request,
            "min_psw": settings["min_psw_length"],
            "max_psw": settings["max_psw_length"],
        }
        return await jinja2_async_render("hplus/admin/user/user_psw_expired_modify.html", ctx=temp_etx)

    async def post(self, request: Request):
        success, data = UserPswModifyForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["errors"] = data
            return json(self.res_json)
        # 手动验证密码长度
        success, res = await validate_password_length(data.new_password)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["errors"] = {"new_password": res}
            return json(self.res_json)
        # 从当前会话中获取密码过期用户ID, 验证用户是否存在
        psw_expired_user_id = request.ctx.session.get(request.app.config.CUSTOM_SESSION_PSW_EXPIRED)
        user = await User.get_or_none(pk=psw_expired_user_id)
        if user is None:
            self.res_json["status_code"] = 403
            self.res_json["errors"] = "该用户不存在"
            return json(self.res_json)
        # 验证旧密码是否正确
        if not await user.check_psw(data.old_password):
            self.res_json["status_code"] = 406
            self.res_json["errors"] = {"old_password": "旧密码错误"}
            return json(self.res_json)
        # 验证新密码与旧密码是否相同
        if data.new_password == data.old_password:
            self.res_json["status_code"] = 406
            self.res_json["errors"] = {"new_password": "新密码不能与旧密码相同"}
            return json(self.res_json)
        # 修改密码
        await user.set_psw(data.new_password)
        await user.save()
        return json(self.res_json)
