# Author: Q
# Date:   2023-5-7
# Desc:   用户登录失败锁定处理器

from enum import IntEnum
from sanic import Request


class LoginFieldLockPolicy(IntEnum):
    """用户登录失败锁定策略"""
    no_lock = 0     # 不锁定
    lock_user = 1   # 锁定用户
    lock_ip = 2     # 锁定IP


async def login_field_lock_check(request: Request):
    """用户登录失败锁定检查"""
    pass
