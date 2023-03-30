# Author: Q
# Date:   2023-3-28
# Desc:   用户文章模型(测试)

from tortoise import fields
from .base import AbstractPKModel, MixinTimeFiled


class Artile(AbstractPKModel, MixinTimeFiled):
    title = fields.CharField(max_length=100, null=False, index=True, description='文章标题')
    author = fields.ForeignKeyField("all_models.User", related_name="articles", description="文章作者")
