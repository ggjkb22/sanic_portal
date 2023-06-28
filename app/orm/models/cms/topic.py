# Author: Q
# Date:   2023-6-10
# Desc:   CMS栏目数据模型

import orjson
from typing import Dict
from enum import IntEnum
from tortoise import fields
from sanic import Sanic
from sanic.exceptions import NotFound
from tortoise.transactions import in_transaction
from app.orm.models.base import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled
from app.orm.models.cms.subsite import SubSite
from app.tools.state_check.subsite_check import subsite_exists_check


class Topic(AbstractPKModel, MixinTimeFiled, MixinViewCountFiled):
    """
    子站栏目数据模型
        1.与权限系统中的权限模型为一对一关系
        2.与自身存在一对多关系,用以无限嵌套子栏目(邻接关系列表)
        3.与子站是多对一关系
        4.与用户是多对一关系
        5.has_content字段表示是否存在内容(如果为False,表示它是个"单页";如果has_content则显示"栏目页",否则直接显示"单页展示内容")
        6.parent_topic为空则表示
    """
    name = fields.CharField(max_length=160, null=False, description="栏目名称")
    prefix_path = fields.CharField(max_length=320, null=False, index=True, description="栏目路径前缀")
    description = fields.CharField(max_length=500, null=True, description="备注")
    sort_num = fields.IntField(default=1, null=False, description="排序顺序")
    have_external_link = fields.BooleanField(default=False, description="是否有外部链接")
    external_link = fields.CharField(max_length=2083, null=True, description="外部链接")
    custom_topic_template = fields.CharField(max_length=500, null=True, description="栏目所属内容的前端渲染模板")
    have_text = fields.BooleanField(default=False, description="栏目本身是否有内容")
    custom_topic_text_template = fields.CharField(max_length=500, null=True, description="栏目本身内容的前端渲染模板")
    parent = fields.ForeignKeyField("all_models.Topic", on_delete=fields.RESTRICT, null=True, related_name="childrens",
                                    description="父栏目")
    creator = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False, related_name="topics",
                                     description="创建者")
    subsite = fields.ForeignKeyField("all_models.SubSite", related_name="topics", null=False, on_delete=fields.RESTRICT,
                                     description="所属子站")
    childrens: fields.ReverseRelation["Topic"]
    contents: fields.ReverseRelation["Content"]
    topic_text: fields.ReverseRelation["TopicText"]  # 栏目内容
    roles: fields.ManyToManyRelation["Role"]  # 与User多对多关系
    role_topic_rel: fields.ReverseRelation["RoleTopicRel"]
    # 图片、视频、附件 都使用JSON格式进行存储
    attachment_images = fields.JSONField(null=True, description="封面图")
    attachment_videos = fields.JSONField(null=True, description="视频")
    attachment_files = fields.JSONField(null=True, description="附件")

    class Meta:
        table = "cms_topic"
        table_description = "CMS栏目数据模型"
        ordering = ("sort_num", "id")
        unique_together = (('subsite', 'prefix_path'),)  # 联合唯一(用户ID与角色ID)

    @classmethod
    async def auto_create(cls, create_data: Dict[str, str], subsite_prefix: str) -> "Topic":
        """创建站点栏目"""
        async with in_transaction() as connect:
            topic = await cls.create(**create_data)
            # 清空当前站点的栏目缓存
            cache_redis = Sanic.get_app().ctx.cache_redis
            await cache_redis.del_cache(f"{subsite_prefix}_all_topic_permissions")
        return topic

    @classmethod
    async def auto_get_all_topic(cls, subsite_prefix: str, return_type: str = "str"):
        """
        配合缓存获取单个子站的栏目的小部分信息
        主要用于所有站点数据权限的快速显示
        """
        # 检查站点是否存在
        subsite = await subsite_exists_check(subsite_prefix)
        cache_redis = Sanic.get_app().ctx.cache_redis
        # 从缓存中读取子站的所有栏目
        topics_cache, set_topics_cache = await cache_redis.auto_cache(f"{subsite_prefix}_all_topic_permissions",
                                                                      return_type=return_type)
        # 缓存没有则去sql读取
        if topics_cache is None:
            topics_cache = await cls.filter(subsite=subsite).values("id", "name", "prefix_path", "sort_num",
                                                                    "parent_id")
            res_json = orjson.dumps(topics_cache)
            await set_topics_cache(res_json)
            if return_type == "str":
                return res_json
            else:
                return topics_cache
        else:
            return topics_cache


class TopicText(AbstractPKModel):
    """
    栏目内容数据模型
        1.Topic 的 has_content字段为True时,则一对一新增一个该记录
        2.因为该数据可能很长很大,因此我们为了Topic模型的加载速度,将其单独分出来
    """
    text = fields.TextField(null=True, description="栏目内容文本")
    topic = fields.OneToOneField("all_models.Topic", null=False, on_delete=fields.CASCADE,
                                 related_name="topic_text")

    class Meta:
        table = "cms_topic_text"
        table_description = "CMS栏目内容数据模型"
        ordering = ("id",)


class TopicDataPermission(IntEnum):
    """栏目数据权限枚举类"""
    publish = 1
    audit = 2


class RoleTopicRel(AbstractPKModel):
    """Role与Topic多对多关联表"""
    role = fields.ForeignKeyField("all_models.Role", related_name="role_topic_rel", null=False,
                                  on_delete=fields.CASCADE, description="与角色关联的外键")
    topic = fields.ForeignKeyField("all_models.Topic", related_name="role_topic_rel", null=False,
                                   on_delete=fields.CASCADE, description="与栏目关联的外键")
    data_level = fields.IntEnumField(TopicDataPermission, null=False, description="角色的栏目数据权限等级")

    class Meta:
        table = "auth_role_topic_rel"
        table_description = '权限系统中的角色与栏目的多对多中间表'
        ordering = ('id',)
        unique_together = (('role', 'topic'),)  # 联合唯一(用户ID与角色ID)
