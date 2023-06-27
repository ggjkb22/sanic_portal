# Author: Q
# Date:   2023-6-24
# Desc:   后台站点栏目管理相关视图函数

import orjson
from typing import Dict, Any, List, Union, Tuple
from datetime import datetime
from sanic import Request, json
from sanic.views import HTTPMethodView
from sanic.response import ResponseStream
from tortoise.expressions import Q
from app.orm.models.auth import User
from app.orm.models.cms import SubSite, Topic
from app.verify.args.admin import TopicSearchArgs
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.tools.state_check.permission_check import hplus_menu_permission_check
from app.tools.data_export import async_data_export_xlsx
from app.tools.state_check.subsite_check import subsite_exists_check

__all__ = ("TopicTableView", "TopicsDataView", "TopicAddView")


class TopicTableView(HTTPMethodView):
    """栏目列表视图"""

    async def get(self, request: Request, subsite_prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # 检查站点是否存在
        subsite = await subsite_exists_check(subsite_prefix)
        await hplus_menu_permission_check(current_user, request.path)
        temp_ctx = {
            "request": request,
            "subsite": subsite,
        }
        return await jinja2_async_render("hplus/admin/subsite/topic/topic_table.html", temp_ctx)


class TopicsDataView(HTTPMethodView):
    """栏目数据视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "获取子站信息成功"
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
                                    Q(description__icontains=filter_v), Q(prefix_path__icontains=filter_v),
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

    async def get(self, request: Request, subsite_prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 检查站点是否存在
        subsite = await subsite_exists_check(subsite_prefix)
        # 查询参数查询
        success, data = TopicSearchArgs.validate_sanic_args(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "查询参数验证失败"
            self.res_json["errors"] = data.get(list(data.keys())[0])
            return json(self.res_json)
        values = ["id", "name", "prefix_path", "description", "sort_num", "have_external_link", "creator",
                  "views_today", "views_week", "views_month", "views_total", "create_datetime", "modify_datetime"]
        del values[6]
        search_dict = data.dict(exclude_unset=True, exclude_none=True, exclude={"order", "sort"})
        need_filter, q_express = self.generate_search_q(search_dict)
        if not need_filter:
            search_filter = Topic.filter(subsite=subsite).select_related("creator__username")
        else:
            search_filter = SubSite.filter(subsite=subsite).filter(Q(*q_express, join_type="AND")).select_related(
                "creator__username")
        if request.args.get("export") == "xlsx":
            topics = await search_filter.order_by("sort_num").values(*values, creator="creator__username")
            byte_stream = await async_data_export_xlsx(topics,
                                                       ["栏目ID", "栏目名称", "栏目路径前缀", "描述", "排序顺序",
                                                        "是否存在外链", "当日访问量", "周访问量", "月访问量",
                                                        "总访问量", "创建时间", "修改时间", "创建者"])

            async def _stream_fn(response):
                while True:
                    content = byte_stream.read(4096)
                    if len(content) < 1:
                        break
                    await response.write(content)

            response = ResponseStream(_stream_fn, content_type="application/octet-stream")
            response.headers["Content-Disposition"] = f"attachment; filename={subsite.name}站点栏目数据导出.xlsx"
            return response
        else:
            topics = await search_filter.order_by("sort_num").values(*values, "parent_id",
                                                                     creator="creator__username")
            topic_total = await search_filter.count()
            self.res_json["rows"] = topics
            self.res_json["total"] = topic_total
            return json(self.res_json, dumps=orjson.dumps)


class TopicAddView(HTTPMethodView):
    """添加栏目视图"""

    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "栏目添加成功"
        }

    async def get(self, request: Request, subsite_prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 检查站点是否存在
        subsite = await subsite_exists_check(subsite_prefix)
        # 获取所有菜单权限
        temp_ctx = {
            "request": request,
            "subsite": subsite,
        }
        return await jinja2_async_render("hplus/admin/subsite/topic/topic_add_form.html", temp_ctx)

    async def post(self, request: Request, subsite_prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 检查站点是否存在
        subsite = await subsite_exists_check(subsite_prefix)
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
