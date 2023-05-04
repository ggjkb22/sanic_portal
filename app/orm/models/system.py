# Author: Q
# Date:   2023-5-3
# Desc:   后台系统设置数据模型


from tortoise import fields
from app.orm.models.base import AbstractPKModel
from app.conf import get_config


custom_config = get_config()

class SystemSetting(AbstractPKModel):
    """系统设置数据模型"""
    min_psw_length = fields.SmallIntField(null=False, description='密码最小长度')
    max_psw_length = fields.SmallIntField(null=False, description='密码最大长度')
    psw_change_max_age = fields.SmallIntField(null=False, description='密码使用期限(单位:天)')
    session_idle_logout_max_age = fields.SmallIntField(null=False, description='会话空闲登出时间(单位:分钟)')
    login_failed_lock_number = fields.SmallIntField(null=False, description='用户登录失败锁定次数')
    login_failed_lock_max_age = fields.SmallIntField(null=False, description='用户登录失败锁定时间(单位:分钟)')

    class Meta:
        table = 'system_settings'
        table_description = '系统设置数据模型'
        ordering = ('id',)

    @classmethod
    async def upgrade_redis(cls, cache_redis):
        """将系统配置更新到缓存中"""
        change_cache_data, _ = await cache_redis.auto_cache(custom_config.CUSTOM_APP_SETTINGS_CHANGED_KEY)


    




