# Author: Q
# Date:   2023-5-13
# Desc:   角色数据模型

from sanic import Sanic
from tortoise import fields
from app.orm.models.base import AbstractPKModel, MixinTimeFiled

__all__ = ("Role", "UserRoleRel")


class Role(AbstractPKModel, MixinTimeFiled):
    """
    权限验证系统角色数据模型
    """
    name = fields.CharField(max_length=50, null=False, unique=True, index=True, description="角色名称")
    description = fields.CharField(max_length=300, null=True, description="备注")

    users: fields.ManyToManyRelation["User"]  # 与User多对多关系
    user_role_rel: fields.ReverseRelation["UserRoleRel"]  # 与auth_user_role_rel中间表一对多关系
    # 与 MenuPermission 多对多关系(使用默认中间表)
    menu_permissions = fields.ManyToManyField("all_models.MenuPermission", related_name="roles", on_delete="CASCADE",
                                              through="auth_role_menu_permission",
                                              description="角色的菜单权限")

    class Meta:
        table = 'auth_role'
        table_description = '权限系统中的角色数据模型'
        ordering = ('id',)


class UserRoleRel(AbstractPKModel):
    """User与Role多对多关联表"""
    user = fields.ForeignKeyField("all_models.User", related_name="user_role_rel", null=False,
                                  on_delete=fields.CASCADE, description="与用户关联的外键")
    role = fields.ForeignKeyField("all_models.Role", related_name="user_role_rel", null=False,
                                  on_delete=fields.CASCADE, description="与角色关联的外键")
    join_datetime = fields.DatetimeField(auto_now_add=True, description="用户设置为该角色的时间")

    class Meta:
        table = "auth_user_role_rel"
        table_description = '权限系统中的用户与角色的多对多中间表'
        ordering = ('id',)
        unique_together = (('user', 'role'),)  # 联合唯一(用户ID与角色ID)
