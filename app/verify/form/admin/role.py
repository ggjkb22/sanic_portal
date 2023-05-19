# Author: Q
# Date:   2023-4-28
# Desc:   后台用户表单验证

from typing import Set, Tuple, Optional
from pydantic import Field, validator
from app.verify.form.base import SanicFormBaseModel


class RoleAddForm(SanicFormBaseModel):
    """用户添加表单"""
    name: str = Field(default=..., min_length=1, max_length=50, description="角色名")
    description: str = Field(default=None, max_length=300, description='备注')
    can_use: bool = Field(default=True, description='是否可用')

    # 验证器
    _validate_username_regexp = validator("username", allow_reuse=True)(validate_username_regexp)
    _validate_password_strength = validator("password", allow_reuse=True)(validate_password_strength)
