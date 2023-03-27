# Author: Q
# Date:   2023-3-22
# Desc:   自定义CSRF异常类

from sanic.exceptions import SanicException
from sanic import Request, text


class MtvCsrfValidateException(SanicException):
    """MTV模式下的CSRF验证失败异常类"""
    status_code = 403
    message = "CSRFToken 验证失败"

    @staticmethod
    def error_handler(request: Request, exception: SanicException):
        """CSRF验证失败异常处理"""
        return text(exception.message, status=exception.status_code)
