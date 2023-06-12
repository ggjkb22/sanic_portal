# Author: Q
# Date:   2023-6-10
# Desc:   CMS内容数据模型


from datetime import datetime
from enum import IntEnum
from tortoise import fields
from app.orm.models.base import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled


class ContentStatus(IntEnum):
    """内容的状态枚举类型"""
    draft = 0  # 草稿
    check_pending = 1  # 待审核
    check_back = 2  # 退回修改
    check_approve = 3  # 审核通过
    recycle_bin = 4  # 回收站


class Content(AbstractPKModel, MixinTimeFiled, MixinViewCountFiled):
    """
    内容数据库模型
        **内容审核状态及信息
            1. is_deleted 表示是否删除(软删除),标记删除的content会放进回收站并定期删除
            2. 如果是置顶信息,则放在

        **内容访问数量

        **内容文本
            1. 内容文本大多含有大量内容,虽然也可以使用ORM的only等方法按需加载
            2. 但为了保证不影响速度,还是将其单独分出来

        **内容拓展信息
            1. 内容的字段较多,为了加快前端的渲染,我们通过分表将不需要在后台第一个页面显示的数据单独分出去
            2. is_top 表示是否在该栏目置顶
            
        **内容类型模型:
            1.与内容模型是一对多关系
    """
    title = fields.CharField(max_length=500, null=False, index=True, description="标题")
    external_link = fields.CharField(max_length=2083, null=True, description="外部链接")
    status = fields.IntEnumField(ContentStatus, null=False, description="状态")
    is_top = fields.BooleanField(default=False, description="是否置顶")
    is_top_datetime = fields.DatetimeField(null=True, description="置顶时间")
    check_back_reason = fields.CharField(max_length=500, null=True, description="退回修改原因")
    check_back_datetime = fields.DatetimeField(null=True, description="退回修改时间")
    check_approve_datetime = fields.DatetimeField(null=True, description="审核通过时间")
    recycle_bin_datetime = fields.DatetimeField(null=True, description="加入回收站时间")
    sort_datetime = fields.DatetimeField(null=False, default=datetime.now, description="排序时间")
    custom_content_template = fields.CharField(max_length=500, null=False, description="内容的前端渲染模板")
    authors = fields.CharField(max_length=300, null=True, description="作者")
    content_types = fields.ManyToManyField("all_models.ContentType", related_name="contents", through="cms_content_content_type",
                                            description="内容类型")
    topic = fields.ForeignKeyField("all_models.Topic", on_delete=fields.RESTRICT, null=False, related_name="contents",
                                    description="所属栏目")
    check_back_user = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=True, related_name="check_back_contents",
                                             description="退回人")
    check_approve_user = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=True, related_name="check_approve_contents",
                                    description="审核人")
    recycle_bin_user = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=True, related_name="recycle_bin_contents",
                                    description="删除人")
    creator = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False, related_name="contents",
                                    description="创建者")
    # ContentText 一对一关系
    content_text: fields.ReverseRelation["ContentText"]
    # 图片、视频、附件 都使用JSON格式进行存储
    attachment_images = fields.JSONField(null=True, description="封面图")
    attachment_videos = fields.JSONField(null=True, description="视频")
    attachment_files = fields.JSONField(null=True, description="附件")

    class Meta:
        table = "cms_content"
        table_description = "CMS内容数据模型"
        ordering = ("-is_top", "-is_top_datetime", "-sort_datetime", "-create_datetime", "-modify_datetime")


class ContentText(AbstractPKModel):
    """
    内容的内容文本的数据库模型
        1.因为该数据可能很长很大,因此我们为了Topic模型的加载速度,将其单独分出来(好像也是可以不分,然后用only做)
    """
    text = fields.TextField(null=True, description="内容文本")
    content = fields.OneToOneField("all_models.Content", related_name="content_text")

    class Meta:
        table = "cms_content_text"
        table_description = "CMS内容的文本数据模型"
        ordering = ("id",)


class ContentType(AbstractPKModel, MixinTimeFiled):
    """
    内容类型
        1.用于动态生成内容的类型
        2.内容类型可用于前端进行特定区域展示
    """
    name = fields.CharField(max_length=100, null=False, unique=True, description="内容类型名称")
    description = fields.CharField(max_length=300, null=True, description="备注")
    creator = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False, related_name="content_types",
                                    description="创建者")
    contents: fields.ManyToManyRelation["Content"]

    class Meta:
        table = "cms_content_type"
        table_description = "CMS内容类型的数据模型"
        ordering = ("id",)
