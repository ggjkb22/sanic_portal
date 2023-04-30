# Author: Q
# Date:   2023-4-28
# Desc:   Admin表单验证

from typing import Set
from pydantic import Field
from .base import SanicFormBaseModel


class UserAddForm(SanicFormBaseModel):
    """用户添加表单"""
    username: str = Field(default=..., min_length=3, max_length=20, description="用户名")
    password: str = Field(default=..., min_length=8, max_length=16, description="密码")
    description: str = Field(default=None, max_length=300, description='备注')
    can_use: bool = Field(default=True, description='是否可用')


class UserDelForm(SanicFormBaseModel):
    """用户删除表单"""
    user_ids: Set[int] = Field(default=..., description="所选的用户ID")

