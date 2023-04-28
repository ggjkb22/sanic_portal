# Author: Q
# Date:   2023-4-28
# Desc:   Admin表单验证

from pydantic import Field
from .base import SanicFormBaseModel


class UserAddForm(SanicFormBaseModel):
    """用户添加表单"""
    username: str = Field(default=..., min_length=3, max_length=20, description="用户名")
    password: str = Field(default=..., min_length=8, max_length=16, description="密码")
    descrption: str = Field(default=None, max_length=300, description='备注')
    is_disable: bool = Field(default=False, description='是否禁用')


