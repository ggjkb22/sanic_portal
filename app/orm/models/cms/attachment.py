# Author: Q
# Date:   2023-6-11
# Desc:   CMS附件(图片/视频/文件)数据模型

from tortoise import fields
from tortoise.signals import post_delete
from app.orm.models.base import AbstractPKModel, MixinTimeFiled


class AttachmentImage(AbstractPKModel):
    """上传的图片数据模型"""
    name = fields.CharField(max_length=200, null=True, description="图片名称")
    path = fields.CharField(max_length=400, null=False, description="图片位置")
    create_datetime = fields.DatetimeField(auto_now_add=True, description='创建时间')
    content = fields.ForeignKeyField("all_models.Content", on_delete=fields.CASCADE)
    uploader = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False,
                                      related_name="attachment_images", description="上传者")

    class Meta:
        table = "cms_attachment_image"
        table_description = "上传的图片数据模型"
        ordering = ("id",)


class AttachmentVideo(AbstractPKModel):
    """上传的视频数据模型"""
    name = fields.CharField(max_length=200, null=True, description="视频名称")
    path = fields.CharField(max_length=400, null=False, description="视频位置")
    create_datetime = fields.DatetimeField(auto_now_add=True, description='创建时间')
    uploader = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False,
                                      related_name="attachment_videos", description="上传者")

    class Meta:
        table = "cms_attachment_video"
        table_description = "上传的视频数据模型"
        ordering = ("id",)


class AttachmentFile(AbstractPKModel):
    """上传的文件数据模型"""
    name = fields.CharField(max_length=200, null=True, description="附件名称")
    path = fields.CharField(max_length=400, null=False, description="附件位置")
    create_datetime = fields.DatetimeField(auto_now_add=True, description='创建时间')
    uploader = fields.ForeignKeyField("all_models.User", on_delete=fields.RESTRICT, null=False,
                                      related_name="attachment_files", description="上传者")

    class Meta:
        table = "cms_attachment_file"
        table_description = "上传的文件数据模型"
        ordering = ("id",)


# 数据模型的信号
@post_delete(AttachmentImage)
async def signal_post_delete(
        sender, instance: AttachmentImage, using_db
) -> None:
    """
    AttachmentImage实例删除信号
        1.该实例被从数据库中删除后,调用该方法删除对应的文件
    """
    print("AttachmentImage 模型实例被删除了.", sender, instance, using_db)


@post_delete(AttachmentVideo)
async def signal_post_delete(
        sender, instance: AttachmentVideo, using_db
) -> None:
    """
    AttachmentVideo实例删除信号
        1.该实例被从数据库中删除后,调用该方法删除对应的文件
    """
    print("AttachmentVideo 模型实例被删除了.", sender, instance, using_db)


@post_delete(AttachmentFile)
async def signal_post_delete(
        sender, instance: AttachmentFile, using_db
) -> None:
    """
    AttachmentFile实例删除信号
        1.该实例被从数据库中删除后,调用该方法删除对应的文件
    """
    print("AttachmentFile 模型实例被删除了.", sender, instance, using_db)
