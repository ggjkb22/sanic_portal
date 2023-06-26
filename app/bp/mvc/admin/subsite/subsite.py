# Author: Q
# Date:   2023-6-13
# Desc:   后台站点管理相关视图函数


import orjson
from typing import Dict, Any, List, Union, Tuple
from datetime import datetime
from sanic import Request, json
from sanic.exceptions import NotFound
from sanic.views import HTTPMethodView
from sanic.response import ResponseStream
from tortoise.expressions import Q
from tortoise.transactions import in_transaction
from app.orm.models.auth import User
from app.orm.models.cms import SubSite
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.tools.state_check.permission_check import hplus_menu_permission_check
from app.verify.args.admin import SubSiteSearchArgs
from app.verify.form.admin.subsite import *
from app.tools.data_export import async_data_export_xlsx

__all__ = ("SubSiteTableView", "SubSitesDataView", "SubSiteAddView", "SubSiteDelView", "SubSiteModifyView", "SubSiteIndexView",
           "SubSitesCanEnterDataView", "SubSiteIndexWelcomeView")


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
            if filter_k == "creator":
                q_list.append(Q(creator__username__icontains=filter_v))
            elif filter_k != "all_keyword_field":
                filter_str_key = f"{filter_k}__icontains"
                q_list.append(Q(**{filter_str_key: filter_v}))
            else:
                q_list.append(Q(Q(id__icontains=filter_v), Q(name__icontains=filter_v),
                                Q(description__icontains=filter_v), Q(prefix_path__icontains=filter_v),
                                Q(recycled_delete_days__icontains=filter_v),
                                Q(creator__username__icontains=filter_v),
                                join_type="OR"))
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


class SubSiteTableView(HTTPMethodView):
    """子站列表视图"""

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/subsite/subsite_table.html", temp_ctx)


class SubSitesDataView(HTTPMethodView):
    """子站数据视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "获取子站信息成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        success, data = SubSiteSearchArgs.validate_sanic_args(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "查询参数验证失败"
            self.res_json["errors"] = data.get(list(data.keys())[0])
            return json(self.res_json)
        offset, limit, order, sort = data.offset, data.limit, data.order, data.sort
        values = ["id", "name", "prefix_path", "description", "sort_num", "recycled_delete_days",
                  "creator", "views_today", "views_week", "views_month", "views_total", "create_datetime",
                  "modify_datetime"]
        if sort not in values:
            sort = "id"
        elif sort == "creator":
            sort = "creator__username"
        del values[6]
        search_dict = data.dict(exclude_unset=True, exclude_none=True, exclude={"offset", "limit", "order", "sort"})
        need_filter, q_express = generate_search_q(search_dict)
        if not need_filter:
            search_filter = SubSite.all().select_related("creator__username")
        else:
            search_filter = SubSite.filter(Q(*q_express, join_type="AND")).select_related("creator__username")
        if request.args.get("export") == "xlsx":
            subsites = await search_filter.order_by(f"{order}{sort}").values(*values, creator="creator__username")
            byte_stream = await async_data_export_xlsx(subsites,
                                                       ["子站ID", "站点名称", "站点路径前缀", "描述", "排序顺序",
                                                        "回收站定期清理间隔", "当日访问量", "周访问量", "月访问量",
                                                        "总访问量", "创建时间", "修改时间", "创建者"])

            async def _stream_fn(response):
                while True:
                    content = byte_stream.read(4096)
                    if len(content) < 1:
                        break
                    await response.write(content)

            response = ResponseStream(_stream_fn, content_type="application/octet-stream")
            response.headers["Content-Disposition"] = "attachment; filename=站点数据导出.xlsx"
            return response
        else:
            subsites = await search_filter.order_by(f"{order}{sort}").offset(offset).limit(limit).values(*values,
                                                                                                         creator="creator__username")
            subsite_total = await search_filter.count()
            self.res_json["rows"] = subsites
            self.res_json["total"] = subsite_total
            return json(self.res_json, dumps=orjson.dumps)


class SubSitesCanEnterDataView(HTTPMethodView):
    """可进入的子站数据视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "获取子站准入信息成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 获取用户权限
        current_user = await User.get_or_none(pk=current_user_id)
        current_user_menu_permissions = await current_user.auto_get_menu_permissions()
        success, data = SubSiteSearchArgs.validate_sanic_args(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "查询参数验证失败"
            self.res_json["errors"] = data.get(list(data.keys())[0])
            return json(self.res_json)
        offset, limit, order, sort = data.offset, data.limit, data.order, data.sort
        values = ["id", "name", "prefix_path", "description", "sort_num", "recycled_delete_days",
                  "creator", "views_today", "views_week", "views_month", "views_total", "create_datetime",
                  "modify_datetime"]
        del values[6]
        if sort not in values:
            sort = "id"
        search_dict = data.dict(exclude_unset=True, exclude_none=True, exclude={"offset", "limit", "order", "sort"})
        need_filter, q_express = generate_search_q(search_dict)
        if not need_filter:
            search_filter = SubSite.all().select_related("creator")
        else:
            search_filter = SubSite.filter(Q(*q_express, join_type="AND")).select_related("creator")
        if request.args.get("export") == "xlsx":
            subsites = await search_filter.order_by(f"{order}{sort}").values(*values, creator="creator__username")
            subsites = [subsite for subsite in subsites if
                        f"/mvc/admin/subsite/{subsite['prefix_path']}/index" in current_user_menu_permissions]
            byte_stream = await async_data_export_xlsx(subsites,
                                                       ["子站ID", "站点名称", "站点路径前缀", "描述", "排序顺序",
                                                        "回收站定期清理间隔", "当日访问量", "周访问量", "月访问量",
                                                        "总访问量", "创建时间", "修改时间", "创建者"])

            async def _stream_fn(response):
                while True:
                    content = byte_stream.read(4096)
                    if len(content) < 1:
                        break
                    await response.write(content)

            response = ResponseStream(_stream_fn, content_type="application/octet-stream")
            response.headers["Content-Disposition"] = "attachment; filename=可管理站点数据导出.xlsx"
            return response
        else:
            subsites = await search_filter.order_by(f"{order}{sort}").offset(offset).limit(limit).values(*values,
                                                                                                         creator="creator__username")
            subsites = [subsite for subsite in subsites if
                        f"/mvc/admin/subsite/{subsite['prefix_path']}/index" in current_user_menu_permissions]
            subsite_all = await SubSite.all().values(*values)
            subsite_all_can_enter = [subsite for subsite in subsite_all if
                                     f"/mvc/admin/subsite/{subsite['prefix_path']}/index" in current_user_menu_permissions]
            subsite_total = len(subsite_all_can_enter)
            self.res_json["rows"] = subsites
            self.res_json["total"] = subsite_total
            return json(self.res_json, dumps=orjson.dumps)


class SubSiteAddView(HTTPMethodView):
    """添加子站视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "站点添加成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 获取所有菜单权限
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("hplus/admin/subsite/subsite_add_form.html", temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 验证表单
        success, data = SubSiteAddForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 验证站点名称是否存在
        subsite_exists = await SubSite.exists(name=data.name)
        if subsite_exists:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"name": "该站点名称已存在"}
            return json(self.res_json)
        # 验证站点路径前缀是否存在
        subsite_exists = await SubSite.exists(prefix_path=data.prefix_path)
        if subsite_exists:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"prefix_path": "该站点路径前缀已存在"}
            return json(self.res_json)
        # 创建站点
        create_data = data.dict()
        create_data.update({"creator": current_user})
        await SubSite.auto_create(create_data)
        return json(self.res_json)


class SubSiteDelView(HTTPMethodView):
    """子站删除视图"""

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
        subsite_id = request.args.get("subsite_id")
        if subsite_id:
            request.form.update({"subsite_ids": [subsite_id]})
        # 验证表单
        success, data = SubSiteDelForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = "表单参数错误"
            return json(self.res_json)
        # 删除站点
        await SubSite.auto_del(data.subsite_ids)
        return json(self.res_json)


class SubSiteModifyView(HTTPMethodView):
    """子站修改视图"""
    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "站点修改成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 站点ID验证
        subsite_id = request.args.get("subsite_id")
        if subsite_id is None:
            return await jinja2_async_render("hplus/admin/layer_iframe_error.html", {"error_msg": "未提供站点ID"})
        subsite = await SubSite.get_or_none(pk=subsite_id)
        if subsite is None:
            return await jinja2_async_render("hplus/admin/layer_iframe_error.html", {"error_msg": "该站点不存在"})
        temp_ctx = {
            "request": request,
            "subsite": subsite,
        }
        return await jinja2_async_render("hplus/admin/subsite/subsite_modify_form.html", temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 表单验证
        success, data = SubSiteModifyForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 站点是否存在
        subsite = await SubSite.get_or_none(pk=data.subsite_id)
        if subsite is None:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = {"subsite_id": "该站点不存在"}
            return json(self.res_json)
        # 修改信息与信息最后更改时间
        await subsite.auto_modify(data)
        return json(self.res_json)


class SubSiteIndexView(HTTPMethodView):
    """单个子站的后台管理界面视图"""

    async def get(self, request: Request, prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # 检查站点是否存在
        subsite = await SubSite.get_or_none(prefix_path=prefix)
        if subsite is None:
            raise NotFound("未找到该站点")
        print(request.path)
        await hplus_menu_permission_check(current_user, request.path)
        # 获取当前登录用户的菜单权限, 用于控制前端菜单的显示
        menu_permissions = await current_user.auto_get_menu_permissions()
        temp_ctx = {
            "request": request,
            "user": current_user,
            "subsite": subsite,
            "menu_permissions": menu_permissions,
        }
        return await jinja2_async_render("hplus/admin/index/subsite/index.html", temp_ctx)


class SubSiteIndexWelcomeView(HTTPMethodView):
    """单个子站的后台管理介绍页面视图"""

    async def get(self, request: Request, prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # 检查站点是否存在
        subsite = await SubSite.get_or_none(prefix_path=prefix)
        if subsite is None:
            raise NotFound("未找到该站点")
        await hplus_menu_permission_check(current_user, f"/mvc/admin/subsite/{subsite.prefix_path}/index")
        
        temp_ctx = {
            "request": request,
            "subsite": subsite,
        }
        return await jinja2_async_render("hplus/admin/index/subsite/welcome.html", ctx=temp_ctx)
