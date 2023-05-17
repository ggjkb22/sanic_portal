# Author: Q
# Date:   2023-5-14
# Desc:   权限数据模型

from tortoise import fields
from app.orm.models.base import AbstractPKModel

__all__ = ("MenuPermission",)


class MenuPermission(AbstractPKModel):
    """权限系统中的菜单权限数据模型"""
    name = fields.CharField(max_length=50, null=False, description="权限名称")
    code = fields.CharField(max_length=100, null=False, unique=True, index=True, description="权限代码")

    # 自关联(父子)
    parent = fields.ForeignKeyField("all_models.MenuPermission", related_name="children", on_delete="CASCADE",
                                    null=True)
    # 与 Role多对多关系(默认中间表)
    roles: fields.ManyToManyRelation["Role"]

    class Meta:
        table = 'auth_menu_permission'
        table_description = '权限系统中的菜单权限数据模型'
        ordering = ('id',)
