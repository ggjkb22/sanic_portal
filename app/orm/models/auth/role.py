# Author: Q
# Date:   2023-5-13
# Desc:   角色数据模型

from tortoise import fields
from app.orm.models.base import AbstractPKModel, MixinTimeFiled

__all__ = ("Role", )


class Role(AbstractPKModel, MixinTimeFiled):
    """
    权限验证系统角色数据模型
    """
    name = fields.CharEnumField(max_length=20, null=False, unique=True, index=True, description="角色名称")
    description = fields.CharEnumField(max_length=300, null=True, description="备注")

    class Meta:
        table = 'auth_role'
        table_description = '权限系统中的角色数据模型'
        ordering = ('id',)
    