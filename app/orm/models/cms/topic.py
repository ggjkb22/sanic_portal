# Author: Q
# Date:   2023-6-10
# Desc:   CMS栏目数据模型

from tortoise import fields
from app.orm.models.base import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled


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
    prefix_path = fields.CharField(max_length=320, null=False, unique=True, index=True, description="栏目路由前缀")
    external_link = fields.CharField(max_length=2083, null=True, description="外部链接")
    has_text = fields.BooleanField(default=False, description="是否有内容")
    custom_topic_template = fields.CharField(max_length=500, null=False, description="栏目的前端渲染模板")
    custom_topic_text_template = fields.CharField(max_length=500, null=False, description="栏目本身内容的前端渲染模板")
    parent = fields.ForeignKeyField("all_models.Topic", on_delete=fields.RESTRICT, null=True, related_name="childrens",
                                    description="父栏目")
    creator = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False, related_name="topics",
                                    description="创建者")
    subsite = fields.ForeignKeyField("all_models.SubSite", related_name="topics", null=False, on_delete=fields.RESTRICT,
                                    description="所属子站")
    childrens: fields.ReverseRelation["Topic"]
    contents: fields.ReverseRelation["Content"]
    topic_text: fields.ReverseRelation["TopicText"]  # 栏目内容
    # 图片、视频、附件 都使用JSON格式进行存储
    attachment_images = fields.JSONField(null=True, description="封面图")
    attachment_videos = fields.JSONField(null=True, description="视频")
    attachment_files = fields.JSONField(null=True, description="附件")

    class Meta:
        table = "cms_topic"
        table_description = "CMS栏目数据模型"
        ordering = ("id",)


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