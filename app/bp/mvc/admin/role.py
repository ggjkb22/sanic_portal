# Author: Q
# Date:   2023-6-7
# Desc:   后台角色管理相关视图函数

import orjson
from typing import Dict, Any, Tuple, Union, List
from datetime import datetime

import ujson
from sanic import Request, json
from sanic.response import ResponseStream
from sanic.views import HTTPMethodView
from tortoise.transactions import in_transaction
from tortoise.expressions import Q
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.auth import Role, User, MenuPermission
from app.tools.state_check.permission_check import hplus_menu_permission_check
from app.verify.form.admin.role import *
from app.verify.args.admin import RoleSearchArgs
from app.tools.data_export import async_data_export_xlsx

__all__ = ("RoleTableView", "RolesDataView", "RoleAddView", "RoleModifyView", "RoleDelView")


class RoleTableView(HTTPMethodView):
    """用户列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/role/role_table.html", temp_ctx)


class RolesDataView(HTTPMethodView):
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
                    q_list.append(Q(Q(id__icontains=filter_v), Q(name__icontains=filter_v),
                                    Q(description__icontains=filter_v), join_type="OR"))
            elif isinstance(filter_v, tuple) or isinstance(filter_v, list):
                if isinstance(filter_v[0], datetime) and isinstance(filter_v[1], datetime):
                    if filter_k != "all_dt_field":
                        filter_dt_key = f"{filter_k}__range"
                        q_list.append(Q(**{filter_dt_key: filter_v}))
                    else:
                        q_list.append(
                            Q(Q(create_datetime__range=filter_v), Q(modify_datetime__range=filter_v),
                              join_type="OR"))
        return True, q_list

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # await hplus_menu_permission_check(current_user, request.path)
        success, data = RoleSearchArgs.validate_sanic_args(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "查询参数验证失败"
            self.res_json["errors"] = data.get(list(data.keys())[0])
            return json(self.res_json)
        offset, limit, order, sort = data.offset, data.limit, data.order, data.sort
        values = ["id", "name", "description", "create_datetime", "modify_datetime"]
        if sort not in values:
            sort = "id"
        search_dict = data.dict(exclude_unset=True, exclude_none=True, exclude={"offset", "limit", "order", "sort"})
        need_filter, q_express = self.generate_search_q(search_dict)
        if not need_filter:
            search_filter = Role.all()
        else:
            search_filter = Role.filter(Q(*q_express, join_type="AND"))
        if request.args.get("export") == "xlsx":
            roles = await search_filter.order_by(f"{order}{sort}").values(*values)
            byte_stream = await async_data_export_xlsx(roles, ["角色ID", "角色名", "描述", "创建时间", "修改时间"])

            async def _stream_fn(response):
                while True:
                    content = byte_stream.read(4096)
                    if len(content) < 1:
                        break
                    await response.write(content)

            response = ResponseStream(_stream_fn, content_type="application/octet-stream")
            response.headers["Content-Disposition"] = "attachment; filename=角色数据导出.xlsx"
            return response
        else:
            roles = await search_filter.order_by(f"{order}{sort}").offset(offset).limit(limit).values(*values)
            role_total = await search_filter.count()
            self.res_json["rows"] = roles
            self.res_json["total"] = role_total
            return json(self.res_json, dumps=orjson.dumps)


class RoleAddView(HTTPMethodView):
    """添加角色视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "角色添加成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 获取所有菜单权限
        all_menu_permissions = await MenuPermission.auto_get_all_menu_permissions(return_type="dict")
        # 打开第一个级别的ztree菜单
        for m_p in all_menu_permissions:
            if m_p["parent_id"] is None:
                m_p["open"] = True
        all_menu_permissions = ujson.dumps(all_menu_permissions)
        temp_ctx = {
            "request": request,
            "all_menu_permissions": all_menu_permissions
        }
        return await jinja2_async_render("hplus/admin/role/role_add_form.html", temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 验证表单
        success, data = RoleAddForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 验证角色名是否存在
        role_exists = await Role.exists(name=data.name)
        if role_exists:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"name": "该角色名已存在"}
            return json(self.res_json)
        # 创建角色
        role = await Role.create(name=data.name, description=data.description)
        # 更新角色权限
        await role.update_menu_permissions(data.menu_permissions)
        return json(self.res_json)


class RoleModifyView(HTTPMethodView):
    """角色修改表单视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "角色修改成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 用户ID验证
        role_id = request.args.get("role_id")
        if role_id is None:
            return await jinja2_async_render("hplus/admin/layer_iframe_error.html", {"error_msg": "未提供角色ID"})
        role = await Role.get_or_none(pk=role_id)
        if role is None:
            return await jinja2_async_render("hplus/admin/layer_iframe_error.html", {"error_msg": "该角色不存在"})
        # 获取所有菜单权限
        all_menu_permissions = await MenuPermission.auto_get_all_menu_permissions(return_type="dict")
        # 获取角色当前菜单权限
        current_role_menu_permissions = await role.auto_get_menu_permissions()
        # 设置前端树状结构的开闭情况
        for m_p in all_menu_permissions:
            if m_p["parent_id"] is None:
                m_p["open"] = True
            if m_p["code"] in current_role_menu_permissions:
                m_p["checked"] = True
        all_menu_permissions = ujson.dumps(all_menu_permissions)
        temp_ctx = {
            "request": request,
            "role": role,
            "all_menu_permissions": all_menu_permissions,
        }
        return await jinja2_async_render("hplus/admin/role/role_modify_form.html", temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 表单验证
        success, data = RoleModifyForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 角色是否存在
        role = await Role.get_or_none(pk=data.role_id)
        if role is None:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"role_id": "该角色不存在"}
            return json(self.res_json)
        # 修改信息与信息最后更改时间
        await role.update_from_dict(data.dict(exclude={"role_id", "menu_permissions"}))
        await role.save()
        # 更新用户角色
        await role.update_menu_permissions(data.menu_permissions)
        return json(self.res_json)


class RoleDelView(HTTPMethodView):
    """角色删除视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "角色删除成功"
        }

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        role_id = request.args.get("role_id")
        if role_id:
            request.form.update({"role_ids": [role_id]})
        # 验证表单
        success, data = RoleDelForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = "表单参数错误"
            return json(self.res_json)
        if 1 in data.role_ids:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = "不能删除初始管理员角色"
            return json(self.res_json)
        async with in_transaction() as connection:
            filter_q = [Q(pk=_id) for _id in data.role_ids]
            roles = await Role.filter(Q(*filter_q, join_type="OR")).delete()
        # 清空用户角色缓存
        for role_id in data.role_ids:
            await request.app.ctx.cache_redis.del_cache(f"role_{role_id}_menu_permissions")
        return json(self.res_json)

