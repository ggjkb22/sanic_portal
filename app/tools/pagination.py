# Author: Q
# Date:   2023-6-5
# Desc:   分页工具

from typing import Tuple
from sanic import Request


def get_pagination_args(request: Request) -> Tuple[int, int, str, str]:
    """获取分页的各项参数"""
    offset: str = request.args.get(request.app.config.CUSTOM_DEFAULT_PAGINATION_OFFSET_KEY)
    offset: int = int(offset) if offset.isdigit() and int(
        offset) >= 0 else request.app.config.CUSTOM_DEFAULT_PAGINATION_OFFSET
    limit: str = request.args.get(request.app.config.CUSTOM_DEFAULT_PAGINATION_LIMIT_KEY)
    limit: int = int(limit) if limit.isdigit() and int(
        limit) > 0 else request.app.config.CUSTOM_DEFAULT_PAGINATION_LIMIT
    # 最多允许一次取出2000条数据
    if limit > request.app.config.CUSTOM_DEFAULT_PAGINATION_MAX_LIMIT:
        limit = request.app.config.CUSTOM_DEFAULT_PAGINATION_MAX_LIMIT
    order = "" if request.args.get(request.app.config.CUSTOM_DEFAULT_PAGINATION_ORDER_KEY) == "asc" else "-"
    sort = request.args.get(request.app.config.CUSTOM_DEFAULT_PAGINATION_SORT_KEY, "id")
    return offset, limit, order, sort
