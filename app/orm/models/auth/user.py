# Author: Q
# Date:   2023-4-16
# Desc:   用户数据模型

from tortoise import fields
from app.orm.models.base import AbstractPKModel, MixinTimeFiled
from app.tools.password.psw_bcrypt import *


class User(AbstractPKModel, MixinTimeFiled):
    username = fields.CharField(max_length=50, null=False, unique=True, index=True, description='用户名')
    hashed_psw = fields.CharField(max_length=256, null=True, description='密码哈希')
    description = fields.CharField(max_length=300, null=True, description='备注')
    is_disable = fields.BooleanField(default=False, null=False, description='是否禁用')

    articles: fields.ReverseRelation["Article"]

    class Meta:
        table = 'auth_user'
        table_description = '权限系统中的用户数据模型'
        ordering = ('id',)

    @property
    def password(self):
        """不允许访问password(本来也只有哈希值)"""
        raise AttributeError("password不可读")
    
    @password.setter
    def password(self, value: str):
        """设置密码哈希"""
        self.hashed_psw = hash_psw(value)

    async def aset_psw(self, value: str):
        """异步设置密码hash"""
        self.hashed_psw = await ahash_psw(value)

    def check_psw(self, value: str):
        """验证密码"""
        return checkout_psw(value, self.hashed_psw)
    
    def acheck_psw(self, value: str):
        """异步验证密码"""
        return acheckout_psw(value, self.hashed_psw)



