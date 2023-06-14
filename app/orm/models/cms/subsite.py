# Author: Q
# Date:   2023-6-9
# Desc:   CMS子站数据模型


from typing import Dict
from tortoise import fields
from tortoise.transactions import in_transaction
from app.orm.models.base import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled
from app.orm.models.auth.permission import MenuPermission
from app.orm.models.auth.role import Role

__all__ = ("SubSite",)


class SubSite(AbstractPKModel, MixinTimeFiled, MixinViewCountFiled):
    """子站模型"""
    name = fields.CharField(max_length=80, unique=True, null=False, description="站点名称")
    prefix_path = fields.CharField(max_length=160, unique=True, null=False, index=True, description="站点路径前缀")
    description = fields.CharField(max_length=500, null=True, description="备注")
    reception_logo = fields.CharField(max_length=200, null=True, description="前台logo")
    backstage_logo = fields.CharField(max_length=200, null=True, description="后台logo")
    recycled_delete_days = fields.IntField(default=30, description="回收站定期清理时间(单位:天)")
    creator = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False, related_name="subsites",
                                     description="创建者")

    # 与栏目的关系
    topics: fields.ReverseRelation["Topic"]

    class Meta:
        table = "cms_subsite"
        table_description = "CMS子站数据模型"
        ordering = ("id",)

    @classmethod
    async def auto_create(cls, create_data: Dict[str, str]):
        """创建子站"""
        async with in_transaction() as connect:
            subsite = await cls.create(**create_data)
            # 创建相关菜单权限
            subsite_menu_permission = await MenuPermission.create(name=f"{subsite.name}管理",
                                        code=f"/mvc/admin/subsite/{subsite.prefix_path}/index")
            # 为初始管理员角色添加子站管理权限
            init_admin_role = await Role.get(pk=1)
            await init_admin_role.menu_permissions.add(subsite_menu_permission)
            await init_admin_role.clear_menu_permissions_cache()

