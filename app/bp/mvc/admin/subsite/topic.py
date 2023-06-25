# Author: Q
# Date:   2023-6-24
# Desc:   后台站点栏目管理相关视图函数


from typing import Dict, Any, List, Union, Tuple
from datetime import datetime
from sanic import Request, json
from sanic.views import HTTPMethodView
from sanic.response import ResponseStream
from sanic.exceptions import NotFound
from tortoise.expressions import Q
from tortoise.transactions import in_transaction
from app.orm.models.auth import User
from app.orm.models.cms import SubSite
from app.verify.args.admin import TopicSearchArgs
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.tools.state_check.permission_check import hplus_menu_permission_check
from app.tools.data_export import async_data_export_xlsx


__all__ = ("TopicTableView", )


class TopicTableView(HTTPMethodView):
    """栏目列表视图"""

    async def get(self, request: Request, prefix: str):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        # 检查站点是否存在
        subsite = await SubSite.get_or_none(prefix_path=prefix)
        if subsite is None:
            raise NotFound("未找到该站点")
        await hplus_menu_permission_check(current_user, f"/mvc/admin/{subsite.prefix_path}/topic/table")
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
        del values[6]
        search_dict = data.dict(exclude_unset=True, exclude_none=True, exclude={"offset", "limit", "order", "sort"})
        need_filter, q_express = generate_search_q(search_dict)
        if not need_filter:
            search_filter = SubSite.all().select_related("creator")
        else:
            search_filter = SubSite.filter(Q(*q_express, join_type="AND")).select_related("creator")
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
