# Author: Q
# Date:   2023-3-22
# Desc:   自定义异常类汇总

from typing import Union
from tortoise.exceptions import IntegrityError
from sanic import Sanic, Blueprint
from app.tools.csrf_protect import CsrfValidateException
from app.tools.state_check.login_state import LoginCheckError, LogoutCheckError
from app.tools.state_check.menu_permission_check import PermissionDeniedError
from .integreity_err_handler import integrity_mvc_error_handler


def register_mvc_error_handler(app: Union[Sanic, Blueprint]):
    """注册MVC蓝图组全局错误验证处理器"""
    # CSRF 验证错误处理
    app.exception(CsrfValidateException)(CsrfValidateException.mvc_error_handler)
    # 登录登出验证错误处理
    app.exception(LoginCheckError)(LoginCheckError.mvc_error_handler)
    app.exception(LogoutCheckError)(LogoutCheckError.mvc_error_handler)
    app.exception(PermissionDeniedError)(PermissionDeniedError.mvc_error_handler)
    # 数据存在关联错误处理
    app.exception(IntegrityError)(integrity_mvc_error_handler)