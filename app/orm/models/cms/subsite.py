# Author: Q
# Date:   2023-6-9
# Desc:   CMS子站数据模型


from typing import Dict, Set
from sanic import Sanic
from tortoise import fields
from tortoise.expressions import Q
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

    @property
    def menu_permission_code(self):
        return f"/mvc/admin/subsite/{self.prefix_path}/index"

    class Meta:
        table = "cms_subsite"
        table_description = "CMS子站数据模型"
        ordering = ("id",)

    @classmethod
    async def auto_create(cls, create_data: Dict[str, str]) -> "SubSite":
        """创建子站"""
        async with in_transaction() as connect:
            subsite = await cls.create(**create_data)
            # 创建相关菜单权限
            subsite_menu_permission = await MenuPermission.create(name=f"{subsite.name}管理",
                                                                  code=subsite.menu_permission_code)
            # 为初始管理员角色添加子站管理权限
            init_admin_role = await Role.get(pk=1)
            await init_admin_role.menu_permissions.add(subsite_menu_permission)
            # 清空菜单权限缓存
            await MenuPermission.clear_all_menu_permissions_cache()
            # 清空初始管理员角色菜单权限缓存
            await init_admin_role.clear_menu_permissions_cache()
        return subsite

    @classmethod
    async def auto_del(cls, subsite_ids: Set[int]):
        """批量删除子站"""
        async with in_transaction() as connection:
            filter_q = [Q(pk=_id) for _id in subsite_ids]
            # 相关的菜单权限也要删除
            async for subsite in SubSite.filter(Q(*filter_q, join_type="OR")):
                await MenuPermission.filter(code=subsite.menu_permission_code).delete()
                await subsite.delete()
            # 都删除之后清空数据db的缓存
            cache_redis = Sanic.get_app().ctx.cache_redis
            await cache_redis.flushdb()
