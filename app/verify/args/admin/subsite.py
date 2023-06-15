# Author: Q
# Date:   2023-6-13
# Desc:   后台子站查询参数

from datetime import datetime
from typing import Tuple, Optional
from pydantic import Field, validator
from app.verify import SanicVerifyBaseModel
from app.verify.utils_validates import *

__all__ = ("SubSiteSearchArgs",)


class SubSiteSearchArgs(SanicVerifyBaseModel):
    """用户信息查询的请求参数验证"""
    sort: Optional[str] = Field(default=None, description="用于排序的字段")
    order: Optional[str] = Field(default=None, description="排序方式")
    offset: Optional[int] = Field(default=None, ge=0, description="偏移量")
    limit: Optional[int] = Field(default=None, gt=0, description="限制数")
    id: Optional[str] = Field(default=None, description="子站ID字段的查询关键词")
    name: Optional[str] = Field(default=None, description="站点名称字段的查询关键词")
    prefix_path: Optional[str] = Field(default=None, description="站点路径前缀字段的查询关键词")
    description: Optional[str] = Field(default=None, description="描述字段的查询关键词")
    recycled_delete_days: Optional[int] = Field(default=None, description="回收站定期清理时间字段的查询关键词")
    creator: Optional[str] = Field(default=None, description="创建者字段的查询关键词")
    all_keyword_field: Optional[str] = Field(default=None, description="所有字段的查询关键词")
    create_datetime: Optional[Tuple[datetime, datetime]] = Field(default=None, description="创建日期的查询范围")
    modify_datetime: Optional[Tuple[datetime, datetime]] = Field(default=None, description="修改日期的查询范围")
    all_dt_field: Optional[Tuple[datetime, datetime]] = Field(default=None, description="所有时间的查询范围")

    # 验证器
    # 出于性能考虑， 默认值为None且值也为None时， 默认情况下不会调用validator
    # 需要添加always=True来调用， 且always=True最好和pre=True一起使用
    _validate_sort = validator("sort", allow_reuse=True, always=True)(sort_validate)
    _validate_order = validator("order", allow_reuse=True, always=True)(order_validate)
    _validate_offset = validator("offset", allow_reuse=True, always=True)(offset_validate)
    _validate_limit = validator("limit", allow_reuse=True, always=True)(limit_validate)
    _validate_dt_order = validator("create_datetime", "modify_datetime", "all_dt_field", allow_reuse=True)(
        dt_range_tuple_asc)
