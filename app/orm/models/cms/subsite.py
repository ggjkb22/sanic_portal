# Author: Q
# Date:   2023-6-9
# Desc:   CMS子站数据模型


from typing import Dict, Set
from sanic import Sanic
from tortoise import fields
from tortoise.expressions import Q, RawSQL
from tortoise.transactions import in_transaction
from app.orm.models.base import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled
from app.orm.models.auth.permission import MenuPermission
from app.orm.models.auth.role import Role
from app.verify.form.admin.subsite import SubSiteModifyForm

__all__ = ("SubSite",)


class SubSite(AbstractPKModel, MixinTimeFiled, MixinViewCountFiled):
    """子站模型"""
    name = fields.CharField(max_length=80, unique=True, null=False, description="站点名称")
    prefix_path = fields.CharField(max_length=160, unique=True, null=False, index=True, description="站点路径前缀")
    description = fields.CharField(max_length=500, null=True, description="备注")
    reception_logo = fields.CharField(max_length=200, null=True, description="前台logo")
    backstage_logo = fields.CharField(max_length=200, null=True, description="后台logo")
    recycled_delete_days = fields.IntField(default=30, null=False, description="回收站定期清理时间(单位:天)")
    sort_num = fields.IntField(default=1, null=False, description="排序顺序")
    creator = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False, related_name="subsites",
                                     description="创建者")

    # 与栏目的关系
    topics: fields.ReverseRelation["Topic"]

    @property
    def index_menu_permission_code(self):
        """进入本站点管理后台的菜单权限代码"""
        return f"/mvc/admin/subsite/{self.prefix_path}/index"

    @property
    def topic_table_menu_permission_code(self):
        """本站点栏目列表的菜单权限代码"""
        return f"/mvc/admin/{self.prefix_path}/topic/table"

    @property
    def topic_data_menu_permission_code(self):
        """本站点栏目数据的菜单权限代码"""
        return f"/mvc/admin/{self.prefix_path}/topic/data"

    @property
    def topic_add_menu_permission_code(self):
        """本站点添加栏目的菜单权限代码"""
        return f"/mvc/admin/{self.prefix_path}/topic/add"

    @property
    def topic_del_menu_permission_code(self):
        """本站点删除栏目的菜单权限代码"""
        return f"/mvc/admin/{self.prefix_path}/topic/del"

    @property
    def topic_modify_menu_permission_code(self):
        """本站点修改栏目的菜单权限代码"""
        return f"/mvc/admin/{self.prefix_path}/topic/modify"

    class Meta:
        table = "cms_subsite"
        table_description = "CMS子站数据模型"
        ordering = ("sort_num", "id")

    @classmethod
    async def auto_create(cls, create_data: Dict[str, str]) -> "SubSite":
        """创建子站"""
        async with in_transaction() as connect:
            subsite = await cls.create(**create_data)
            # 创建相关菜单权限
            subsite_mg_menu_permission = await MenuPermission.create(name=f"{subsite.name}管理",
                                                                     code=subsite.index_menu_permission_code)
            stt_menu_permission = await MenuPermission.create(name=f"栏目管理",
                                                              code=subsite.topic_table_menu_permission_code,
                                                              parent=subsite_mg_menu_permission)
            stdata_menu_permission = await MenuPermission.create(name=f"栏目数据",
                                                                 code=subsite.topic_data_menu_permission_code,
                                                                 parent=subsite_mg_menu_permission)
            stadd_menu_permission = await MenuPermission.create(name=f"添加栏目",
                                                                code=subsite.topic_add_menu_permission_code,
                                                                parent=subsite_mg_menu_permission)
            stdel_menu_permission = await MenuPermission.create(name=f"删除栏目",
                                                                code=subsite.topic_del_menu_permission_code,
                                                                parent=subsite_mg_menu_permission)
            stmodify_menu_permission = await MenuPermission.create(name=f"修改栏目",
                                                                   code=subsite.topic_modify_menu_permission_code,
                                                                   parent=subsite_mg_menu_permission)
            # 为初始管理员角色添加子站管理权限
            init_admin_role = await Role.get(pk=1)
            await init_admin_role.menu_permissions.add(subsite_mg_menu_permission, stt_menu_permission,
                                                       stdata_menu_permission, stadd_menu_permission,
                                                       stdel_menu_permission, stmodify_menu_permission)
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
                await MenuPermission.filter(code=subsite.index_menu_permission_code).delete()
                await subsite.delete()
            # 都删除之后清空数据db的缓存
            cache_redis = Sanic.get_app().ctx.cache_redis
            await cache_redis.flushdb()

    async def auto_modify(self, data: SubSiteModifyForm):
        """修改站点重要信息"""
        # 开启SQL输出
        import logging
        logging.basicConfig()
        logging.getLogger('tortoise').setLevel(logging.DEBUG)
        print(self.name, self.prefix_path)
        print(data.name, data.prefix_path)
        async with in_transaction() as connection:
            # 修改菜单权限
            mg_name_mus = await MenuPermission.filter(Q(name=f"{self.name}管理", code__contains=self.prefix_path) | Q(code__contains=self.prefix_path))
            for mg in mg_name_mus:
                mg.name = mg.name.replace(self.name, data.name)
                mg.code = mg.code.replace(self.prefix_path, data.prefix_path)
            await MenuPermission.bulk_update(mg_name_mus, fields=["name", "code"])
            # 修改站点数据
            await self.update_from_dict(data.dict(exclude={"subsite_id",}))
            await self.save()
            # 都修改之后清空数据db的缓存
            cache_redis = Sanic.get_app().ctx.cache_redis
            await cache_redis.flushdb()

