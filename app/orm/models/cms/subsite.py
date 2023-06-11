# Author: Q
# Date:   2023-6-9
# Desc:   CMS子站数据模型


from tortoise import fields
from app.orm.models.base import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled

__all__ = ("SubSite", )

class SubSite(AbstractPKModel, MixinTimeFiled, MixinViewCountFiled):
    """子站模型"""
    name = fields.CharField(max_length=80, unique=True, null=False, description='站点名称')
    prefix_path = fields.CharField(max_length=160, unique=True, null=False, index=True,description='站点路径路由前缀')
    reception_logo = fields.CharField(max_length=200, null=True, description='前台logo')
    backstage_logo = fields.CharField(max_length=200, null=True, description='后台logo')
    recycled_delete_days = fields.IntField(default=30, description='回收站定期清理时间(单位:天)')
    creator: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User', on_delete=fields.RESTRICT,
                                                                        null=False, related_name='subsites',
                                                                        description='创建者')
    
    # 与栏目的关系
    topics: fields.ReverseRelation["Topic"]
    
    class Meta:
        table = 'cms_subsite'
        table_description = 'CMS子站数据模型'
        ordering = ('id',)