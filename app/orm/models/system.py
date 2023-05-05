# Author: Q
# Date:   2023-5-3
# Desc:   后台系统设置数据模型


import ujson
from typing import Union, Dict
from tortoise import fields, Model
from tortoise.transactions import in_transaction, atomic
from app.orm.models.base import AbstractPKModel
from app.orm.utils import t_instance_serialize
from app.conf import get_config

custom_config = get_config()


class SystemSetting(AbstractPKModel):
    """系统设置数据模型"""
    min_psw_length = fields.SmallIntField(null=False, description='密码最小长度')
    max_psw_length = fields.SmallIntField(null=False, description='密码最大长度')
    psw_change_max_age = fields.SmallIntField(null=False, description='密码使用期限(单位:天)')
    session_idle_logout_max_age = fields.SmallIntField(null=False, description='会话空闲登出时间(单位:分钟)')
    login_failed_status = fields.BooleanField(null=False, description="是否开启用户登录失败锁定")
    login_failed_lock_number = fields.SmallIntField(null=False, description='用户登录失败锁定次数')
    login_failed_lock_max_age = fields.SmallIntField(null=False, description='用户登录失败锁定时间(单位:分钟)')

    class Meta:
        table = 'system_settings'
        table_description = '系统设置数据模型'
        ordering = ('id',)

    @classmethod
    @atomic()
    async def get_or_init_setting(cls, serialize=True) -> Union[Dict[str, str], Model]:
        """
        获取系统配置
        如果未初始化则会先使用默认配置进行初始化
        """
        setting = await cls.get_or_none(pk=1)
        if setting is None:
            setting = await cls.create(min_psw_length=custom_config.CUSTOM_DEFAULT_MIN_PSW_LENGTH,
                                       max_psw_length=custom_config.CUSTOM_DEFAULT_MAX_PSW_LENGTH,
                                       psw_change_max_age=custom_config.CUSTOM_DEFAULT_PSW_CHANGE_MAX_AGE,
                                       session_idle_logout_max_age=custom_config.CUSTOM_SESSION_DEFAULT_MAX_AGE,
                                       login_failed_status=custom_config.CUSTOM_DEFAULT_LOGIN_FAILED_STATUS,
                                       login_failed_lock_number=custom_config.CUSTOM_DEFAULT_LOGIN_FAILED_LOCK_NUMBER,
                                       login_failed_lock_max_age=custom_config.CUSTOM_DEFAULT_LOGIN_FAILED_LOCK_MAX_AGE)
        if serialize:
            setting = await t_instance_serialize(cls, setting)
        return setting

    @classmethod
    @atomic()
    async def update_setting(cls, **kwargs) -> Model:
        """更新sql中的系统配置信息"""
        setting = await cls.get_or_init_setting(serialize=False)
        await setting.update_from_dict(kwargs)
        await setting.refresh_from_db()
        return setting

    @classmethod
    async def auto_update_setting_cache(cls, cache_redis, setting: Model = None) -> None:
        """
        将系统配置更新到缓存中
        @params: setting
            如果传入SystemSetting实例,则直接将该实例写入缓存; 否则从sql中重新读取并写入缓存
        """
        _, set_settings_cache = await cache_redis.auto_cache(custom_config.CUSTOM_APP_SETTINGS_KEY, return_type="dict")
        if setting is None:
            setting = await cls.get_or_init_setting()
        setting = ujson.dumps(setting)
        await set_settings_cache(setting)
