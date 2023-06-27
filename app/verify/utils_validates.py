# Author: Q
# Date:   2023-6-6
# Desc:   通用的验证器

import re
from datetime import datetime
from typing import Optional, Tuple
from app.conf import get_config

__all__ = ("offset_validate", "limit_validate", "order_validate", "sort_validate", "dt_range_tuple_asc")

custom_config = get_config()


def offset_validate(offset: Optional[int]):
    """分页的offset参数验证"""
    if offset is None:
        offset = custom_config.CUSTOM_DEFAULT_PAGINATION_OFFSET if custom_config.CUSTOM_DEFAULT_PAGINATION_OFFSET >= 0 else 0
    return offset


def limit_validate(limit: Optional[int]):
    """分页的limit参数验证"""
    if limit is None:
        limit = custom_config.CUSTOM_DEFAULT_PAGINATION_LIMIT if custom_config.CUSTOM_DEFAULT_PAGINATION_LIMIT > 0 else 15
    if limit > custom_config.CUSTOM_DEFAULT_PAGINATION_MAX_LIMIT:
        limit = custom_config.CUSTOM_DEFAULT_PAGINATION_MAX_LIMIT
    return limit


def order_validate(order: Optional[str]):
    """排序的order参数验证"""
    if order is None:
        order = ""
    order = order.strip()
    if order == "asc":
        return ""
    else:
        return "-"


def sort_validate(sort: Optional[str]):
    """排序的sort参数验证"""
    if sort is None:
        sort = custom_config.CUSTOM_DEFAULT_DEFAULT_SORT_KEY
    return sort.strip()


def dt_range_tuple_asc(dt_range_tuple: Tuple[datetime, datetime]):
    """日期时间范围元祖升序排序"""
    return sorted(dt_range_tuple)


def validate_prefix_regexp(prefix: str):
    """路径前缀正则匹配"""
    re_res = re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", prefix)
    if re_res is None:
        raise ValueError("只能包含字母数字与横线")
    return prefix


def validate_external_link(external_link: Optional[str], values):
    """
    外部链接验证(have_external_link字段需要在external_link字段之前声明)
    1.当外部链接为None, 但have_external_link为True时, 修改have_external_link为False
    2.当外部链接不为None时, 修改have_external_link为True
    """
    if external_link is None and values["have_external_link"]:
        values["have_external_link"] = False
    elif external_link is not None and not values["have_external_link"]:
        values["have_external_link"] = True


def validate_topic_text(topic_text: Optional[str], values):
    """
    栏目本身内容验证(have_topic_text字段需要在topic_text字段之前声明)
    1.当topic_text为None, 但have_topic_text为True时, 修改have_topic_text为False
    2.当topic_text不为None时, 修改have_topic_text为True
    """
    if topic_text is None and values["have_topic_text"]:
        values["have_topic_text"] = False
    elif topic_text is not None and not values["have_topic_text"]:
        values["have_topic_text"] = True