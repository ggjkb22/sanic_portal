# Author: Q
# Date:   2023-3-22
# Desc:   自定义异常类汇总

from sanic import Sanic
from pydantic import ValidationError
from .csrf_exception import MtvCsrfValidateException
from .verify_exception import pydantic_verify_error_handler


def register_error_handler(app: Sanic):
    """统一注册全局错误验证处理器"""
    # CSRF 验证错误处理
    app.error_handler.add(MtvCsrfValidateException, MtvCsrfValidateException.error_handler)
    # Pydantic 验证错误处理
    app.error_handler.add(ValidationError, pydantic_verify_error_handler)

