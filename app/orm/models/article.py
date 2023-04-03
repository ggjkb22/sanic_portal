# Author: Q
# Date:   2023-3-28
# Desc:   用户文章模型(测试)

from tortoise import fields
from .base import AbstractPKModel, MixinTimeFiled


class Category(AbstractPKModel, MixinTimeFiled):
    name = fields.CharField(max_length=30, null=False, index=True, description="文章分类")

    parent_category = fields.ForeignKeyField("all_models.Category", related_name="child_categories", null=True,
                                             description="父分类")
    child_categories: fields.BackwardFKRelation["all_models.Category"]


class Tag(AbstractPKModel, MixinTimeFiled):
    name = fields.CharField(max_length=30, null=False, index=True, description="文章标签")
    articles = fields.ManyToManyField("all_models.Article", related_name="tags", null=True, through="article_tag",
                                      forward_key="tag_id", description="标签下的文章")


class Article(AbstractPKModel, MixinTimeFiled):
    title = fields.CharField(max_length=100, null=False, index=True, description='文章标题')

    author = fields.ForeignKeyField("all_models.User", null=False, related_name="articles", description="文章作者")

    tags = fields.BackwardFKRelation["all_models.Tag"]


class ArticleTag(AbstractPKModel, MixinTimeFiled):
    article = fields.ForeignKeyField("all_models.Article")
    tag = fields.ForeignKeyField("all_models.Tag")
    test_field = fields.CharField(max_length=100, null=False, description="中间表测试字段")

    class Meta:
        table = "article_tag"
