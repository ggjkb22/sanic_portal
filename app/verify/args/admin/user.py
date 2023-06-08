# Author: Q
# Date:   2023-6-6
# Desc:   后台用户查询的请求参数验证

from datetime import datetime
from typing import Tuple, Optional
from pydantic import Field, validator
from app.verify import SanicVerifyBaseModel
from app.verify.utils_validates import *

__all__ = ("UserSearchArgs", "RoleSearchArgs")


class UserSearchArgs(SanicVerifyBaseModel):
    """用户信息查询的请求参数验证"""
    sort: Optional[str] = Field(default=None, description="用于排序的字段")
    order: Optional[str] = Field(default=None, description="排序方式")
    offset: Optional[int] = Field(default=None, ge=0, description="偏移量")
    limit: Optional[int] = Field(default=None, gt=0, description="限制数")
    id: Optional[str] = Field(default=None, description="用户ID字段的查询关键词")
    username: Optional[str] = Field(default=None, description="用户名字段的查询关键词")
    description: Optional[str] = Field(default=None, description="描述字段的查询关键词")
    last_login_ip: Optional[str] = Field(default=None, description="最后登录IP字段的查询关键词")
    all_keyword_field: Optional[str] = Field(default=None, description="所有字段的查询关键词")
    can_use: Optional[bool] = Field(default=None, description="根据用户是否可用进行筛选")
    create_datetime: Optional[Tuple[datetime, datetime]] = Field(default=None, description="创建日期的查询范围")
    psw_last_modified_datetime: Optional[Tuple[datetime, datetime]] = Field(default=None,
                                                                            description="密码最后修改日期的查询范围")
    info_last_modified_datetime: Optional[Tuple[datetime, datetime]] = Field(default=None,
                                                                             description="信息最后修改日期的查询范围")
    last_login_dt: Optional[Tuple[datetime, datetime]] = Field(default=None, description="最后登录日期的查询范围")
    all_dt_field: Optional[Tuple[datetime, datetime]] = Field(default=None, description="所有时间的查询范围")

    # 验证器
    _validate_sort = validator("sort", allow_reuse=True)(sort_validate)
    _validate_order = validator("order", allow_reuse=True)(order_validate)
    _validate_offset = validator("offset", allow_reuse=True)(offset_validate)
    _validate_limit = validator("limit", allow_reuse=True)(limit_validate)
    _validate_dt_order = validator("create_datetime", "psw_last_modified_datetime", "info_last_modified_datetime",
                                   "last_login_dt", "all_dt_field", allow_reuse=True)(dt_range_tuple_asc)


class RoleSearchArgs(SanicVerifyBaseModel):
    """角色信息查询的请求参数验证"""
    sort: Optional[str] = Field(default=None, description="用于排序的字段")
    order: Optional[str] = Field(default=None, description="排序方式")
    offset: Optional[int] = Field(default=None, ge=0, description="偏移量")
    limit: Optional[int] = Field(default=None, gt=0, description="限制数")
    id: Optional[str] = Field(default=None, description="角色ID字段的查询关键词")
    name: Optional[str] = Field(default=None, description="角色名字段的查询关键词")
    description: Optional[str] = Field(default=None, description="描述字段的查询关键词")
    all_keyword_field: Optional[str] = Field(default=None, description="所有字段的查询关键词")
    create_datetime: Optional[Tuple[datetime, datetime]] = Field(default=None, description="创建日期的查询范围")
    modify_datetime: Optional[Tuple[datetime, datetime]] = Field(default=None, description="修改日期的查询范围")
    all_dt_field: Optional[Tuple[datetime, datetime]] = Field(default=None, description="所有时间的查询范围")

    # 验证器
    _validate_sort = validator("sort", allow_reuse=True)(sort_validate)
    _validate_order = validator("order", allow_reuse=True)(order_validate)
    _validate_offset = validator("offset", allow_reuse=True)(offset_validate)
    _validate_limit = validator("limit", allow_reuse=True)(limit_validate)
    _validate_dt_order = validator("create_datetime", "modify_datetime", "all_dt_field", allow_reuse=True)(
        dt_range_tuple_asc)
