# Author: Q
# Date:   2023-5-26
# Desc:   后台用户管理相关视图函数

import orjson
from typing import Dict, Any, List, Union, Tuple
from datetime import datetime
from sanic import Request, json, html
from sanic.response import ResponseStream, file_stream
from sanic.views import HTTPMethodView
from tortoise.transactions import in_transaction
from tortoise.expressions import Q
from app.tools.template import jinja2_async_render
from app.orm.models.system import SystemSetting
from app.orm.models.auth.user import User
from app.orm.models.auth.role import Role
from app.verify.form.admin import *
from app.tools.state_check.menu_permission_check import hplus_menu_permission_check
from app.tools.state_check.login_state import login_check
from app.verify.args.admin import UserSearchArgs
from app.tools.data_export import async_data_export_xlsx

__all__ = ("UserPswExpiredView", "UserTableView", "UsersDataView", "UserAddView", "UserDelView", "UserModifyView",
           "UserPswModifyView", "UserAdminModifyView", "UserInfoAdminModifyView", "UserPswAdminModifyView")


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

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "获取用户信息成功"
        }

    @staticmethod
    def generate_search_q(search_dict: Dict[str, Any]) -> Tuple[bool, Union[List[Q], None]]:
        """
        生成查询的Q表达式
        Args:
            search_dict:
                根据pydantic模型的dict返回的字典类型
        Return:
            result-0:
                是否需要过滤
            result-1:
                过滤Q表达式组成的列表
        """
        if not search_dict:
            return False, None
        q_list = []
        for filter_k, filter_v in search_dict.items():
            if isinstance(filter_v, str):
                if filter_k != "all_keyword_field":
                    filter_str_key = f"{filter_k}__icontains"
                    q_list.append(Q(**{filter_str_key: filter_v}))
                else:
                    q_list.append(Q(Q(id__icontains=filter_v), Q(username__icontains=filter_v),
                                    Q(description__icontains=filter_v), Q(last_login_ip__icontains=filter_v),
                                    join_type="OR"))
            elif isinstance(filter_v, bool):
                if filter_k == "can_use":
                    q_list.append(Q(can_use=filter_v))
            elif isinstance(filter_v, tuple) or isinstance(filter_v, list):
                if isinstance(filter_v[0], datetime) and isinstance(filter_v[1], datetime):
                    if filter_k != "all_dt_field":
                        filter_dt_key = f"{filter_k}__range"
                        q_list.append(Q(**{filter_dt_key: filter_v}))
                    else:
                        q_list.append(
                            Q(Q(create_datetime__range=filter_v), Q(psw_last_modified_datetime__range=filter_v),
                              Q(info_last_modified_datetime__range=filter_v), Q(last_login_dt__range=filter_v),
                              join_type="OR"))
        return True, q_list

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # await hplus_menu_permission_check(current_user, request.name)
        success, data = UserSearchArgs.validate_sanic_args(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "查询参数验证失败"
            self.res_json["errors"] = data.get(list(data.keys())[0])
            return json(self.res_json)
        offset, limit, order, sort = data.offset, data.limit, data.order, data.sort
        values = ["id", "username", "description", "can_use", "psw_last_modified_datetime",
                  "last_login_ip", "last_login_dt", "create_datetime", "info_last_modified_datetime"]
        if sort not in values:
            sort = "id"
        search_dict = data.dict(exclude_unset=True, exclude_none=True, exclude={"offset", "limit", "order", "sort"})
        need_filter, q_express = self.generate_search_q(search_dict)
        if not need_filter:
            search_filter = User.all()
        else:
            search_filter = User.filter(Q(*q_express, join_type="AND"))
        if request.args.get("export") == "xlsx":
            users = await search_filter.order_by(f"{order}{sort}").values(*values)
            byte_stream = await async_data_export_xlsx(users,
                                                       ["用户ID", "用户名", "描述", "是否可用", "密码最后修改时间",
                                                        "最后登录IP", "最后登录时间", "创建时间", "信息最后修改时间"])

            async def _stream_fn(response):
                byte_stream.seek(0)
                while True:
                    content = byte_stream.read(4096)
                    if len(content) < 1:
                        break
                    await response.write(content)

            response = ResponseStream(_stream_fn, content_type="application/octet-stream")
            response.headers["Content-Disposition"] = "attachment; filename=用户数据导出.xlsx"
            return response
        else:
            users = await search_filter.order_by(f"{order}{sort}").offset(offset).limit(limit).values(*values)
            user_total = await search_filter.count()
            self.res_json["rows"] = users
            self.res_json["total"] = user_total
            return json(self.res_json, headers={"Content-Disposition": 'attachment; filename="用户数据导出"'},
                        dumps=orjson.dumps)


class UserAddView(HTTPMethodView):
    """添加用户视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "用户添加成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        # 获取系统配置
        settings = await SystemSetting.auto_get_settings()
        # 获取所有角色
        roles = await Role.all().values("id", "name")
        temp_ctx = {
            "request": request,
            "min_psw": settings["min_psw_length"],
            "max_psw": settings["max_psw_length"],
            "roles": roles
        }
        return await jinja2_async_render("hplus/admin/user/user_add_form.html", temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        # 验证表单
        success, data = UserAddForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 手动验证密码长度
        success, res = await validate_password_length(data.password)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"password": res}
            return json(self.res_json)
        # 验证用户名是否存在
        user_exists = await User.exists(username=data.username)
        if user_exists:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"username": "该用户名已存在"}
            return json(self.res_json)
        # 创建用户
        async with in_transaction() as connection:
            user = User(username=data.username, description=data.description, can_use=data.can_use)
            await user.set_psw(data.password)
            await user.save()
        # 更新用户角色
        await user.update_roles(data.roles)
        return json(self.res_json)


class UserModifyView(HTTPMethodView):
    """用户修改表单视图(用户自身使用)"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        user = await User.get_or_none(pk=current_user_id)
        if user is None:
            return await jinja2_async_render("hplus/admin/layer_iframe_error.html", {"error_msg": "该用户不存在"})
        settings = await SystemSetting.auto_get_settings()
        temp_ctx = {
            "request": request,
            "user": user,
            "min_psw": settings["min_psw_length"],
            "max_psw": settings["max_psw_length"],
        }
        return await jinja2_async_render("hplus/admin/user/user_modify_form.html", temp_ctx)


# class UserInfoModifyView(HTTPMethodView):
#     """用户信息修改视图(用户自身使用)"""
#
#     def __init__(self):
#         self.res_json = {
#             "status_code": 200,
#             "message": "个人信息修改成功"
#         }
#
#     async def post(self, request: Request):
#         # 登录状态验证
#         current_user_id = await login_check(request)
#         # 表单验证
#         success, data = UserInfoModifyForm.validate_sanic_form(request)
#         if not success:
#             self.res_json["status_code"] = 406
#             self.res_json["message"] = "表单验证失败"
#             self.res_json["errors"] = data
#             return json(self.res_json)
#         # 用户是否存在
#         user = await User.get_or_none(pk=current_user_id)
#         if user is None:
#             self.res_json["status_code"] = 406
#             self.res_json["message"] = "表单验证失败"
#             self.res_json["errors"] = {"user_id": "该用户不存在"}
#             return json(self.res_json)
#         # 修改信息与信息最后更改时间
#         async with in_transaction() as connection:
#             await user.update_from_dict(data.dict())
#             user.info_last_modified_datetime = datetime.now()
#             await user.save()
#         return json(self.res_json)


class UserPswModifyView(HTTPMethodView):
    """用户密码修改视图(用户自身使用)"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "当前用户密码修改成功"
        }

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        success, data = UserPswModifyForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 手动验证密码长度
        success, res = await validate_password_length(data.new_password)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"new_password": res}
            return json(self.res_json)
        # 用户是否存在
        user = await User.get_or_none(pk=current_user_id)
        if user is None:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"user_id": "该用户不存在"}
            return json(self.res_json)
        # 验证旧密码是否正确
        if not await user.check_psw(data.old_password):
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"old_password": "旧密码错误"}
            return json(self.res_json)
        # 验证新密码与旧密码是否相同
        if data.new_password == data.old_password:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"new_password": "新密码不能与旧密码相同"}
            return json(self.res_json)
        # 修改密码
        await user.set_psw(data.new_password)
        await user.save()
        return json(self.res_json)


class UserAdminModifyView(HTTPMethodView):
    """用户修改表单视图(管理员使用)"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        # 用户ID验证
        user_id = request.args.get("user_id")
        if user_id is None:
            return await jinja2_async_render("hplus/admin/layer_iframe_error.html", {"error_msg": "未提供用户ID"})
        user = await User.get_or_none(pk=user_id)
        if user is None:
            return await jinja2_async_render("hplus/admin/layer_iframe_error.html", {"error_msg": "该用户不存在"})
        settings = await SystemSetting.auto_get_settings()
        # 获取所有角色
        roles = await Role.all().values("id", "name")
        # 获取用户当前角色
        current_user_roles = await user.auto_get_roles()
        temp_ctx = {
            "request": request,
            "user": user,
            "min_psw": settings["min_psw_length"],
            "max_psw": settings["max_psw_length"],
            "roles": roles,
            "current_user_roles": current_user_roles,
        }
        return await jinja2_async_render("hplus/admin/user/user_admin_modify_form.html", temp_ctx)


class UserInfoAdminModifyView(HTTPMethodView):
    """用户信息修改视图(管理员使用)"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "用户信息修改成功"
        }

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        # 表单验证
        success, data = UserInfoAdminModifyForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 用户是否存在
        user = await User.get_or_none(pk=data.user_id)
        if user is None:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"user_id": "该用户不存在"}
            return json(self.res_json)
        # 修改信息与信息最后更改时间
        async with in_transaction() as connection:
            await user.update_from_dict(data.dict(exclude={"roles"}))
            user.info_last_modified_datetime = datetime.now()
            await user.save()
        # 更新用户角色
        await user.update_roles(data.roles)
        return json(self.res_json)


class UserPswAdminModifyView(HTTPMethodView):
    """用户密码修改视图(管理员使用)"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "用户密码修改成功"
        }

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        success, data = UserPswAdminModifyForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 手动验证密码长度
        success, res = await validate_password_length(data.password)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"password": res}
            return json(self.res_json)
        # 用户是否存在
        user = await User.get_or_none(pk=data.user_id)
        if user is None:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"user_id": "该用户不存在"}
            return json(self.res_json)
        # 修改密码
        await user.set_psw(data.password)
        await user.save()
        return json(self.res_json)


class UserDelView(HTTPMethodView):
    """用户删除视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "用户删除成功"
        }

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.name)
        user_id = request.args.get("user_id")
        if user_id:
            request.form.update({"user_ids": [user_id]})
        # 验证表单
        success, data = UserDelForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = "表单参数错误"
            return json(self.res_json)
        if current_user_id in data.user_ids:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = "不能删除当前登录的用户"
            return json(self.res_json)
        async with in_transaction() as connection:
            filter_q = [Q(pk=_id) for _id in data.user_ids]
            users = await User.filter(Q(*filter_q, join_type="OR")).delete()
        # 清空用户角色缓存
        for user_id in data.user_ids:
            await request.app.ctx.cache_redis.del_cache(f"user_{user_id}_roles")
        return json(self.res_json)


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
