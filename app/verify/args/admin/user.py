# Author: Q
# Date:   2023-6-6
# Desc:   后台用户查询的请求参数验证

from datetime import datetime
from typing import Tuple, Optional
from pydantic import Field, validator
from app.verify import SanicVerifyBaseModel
from app.verify.utils_validates import *

__all__ = ("UserSearchArgs",)


class UserSearchArgs(SanicVerifyBaseModel):
    """用户信息查询的请求参数验证"""
    sort: Optional[str] = Field(default=None, description="用于排序的字段")
    order: Optional[str] = Field(default=None, description="排序方式")
    offset: Optional[int] = Field(default=None, ge=0, description="偏移量")
    limit: Optional[int] = Field(default=None, gt=0, description="限制数")
    id: Optional[str] = Field(default=None, description="用户ID字段的查询关键词")
    username: Optional[str] = Field(default=None, description="用户名字段的查询关键词")
    last_login_ip: Optional[str] = Field(default=None, description="最后登录IP字段的查询关键词")
    all_keyword_field: Optional[str] = Field(default=None, description="针对所有字段的查询关键词")
    can_use: Optional[bool] = Field(default=None, description="根据用户是否可用进行筛选")
    create_datetime: Optional[Tuple[Optional[datetime], Optional[datetime]]] = Field(default=None,
                                                                                     description="针对创建日期的查询范围")
    psw_last_modified_datetime: Optional[Tuple[Optional[datetime], Optional[datetime]]] = Field(default=None,
                                                                                                description="针对密码最后修改日期的查询范围")
    info_last_modified_datetime: Optional[Tuple[Optional[datetime], Optional[datetime]]] = Field(default=None,
                                                                                                 description="针对信息最后修改日期的查询范围")
    last_login_dt: Optional[Tuple[Optional[datetime], Optional[datetime]]] = Field(default=None,
                                                                                   description="针对最后登录日期的查询范围")
    all_dt_field: Optional[Tuple[Optional[datetime], Optional[datetime]]] = Field(default=None,
                                                                                  description="针对所有时间的查询范围")

    # 验证器
    _validate_sort = validator("sort", allow_reuse=True)(sort_validate)
    _validate_order = validator("order", allow_reuse=True)(order_validate)
    _validate_offset = validator("offset", allow_reuse=True)(offset_validate)
    _validate_limit = validator("limit", allow_reuse=True)(limit_validate)

