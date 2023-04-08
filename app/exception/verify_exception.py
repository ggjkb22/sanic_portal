# Author: Q
# Date:   2023-4-8
# Desc:   自定义验证异常处理

from pydantic import ValidationError
from sanic import Request, json, redirect


async def pydantic_verify_error_handler(request: Request, exception: ValidationError):
    """Pydantic验证失败异常处理"""
    print(request.url_for(request.endpoint))
    print(request.url)
    return redirect(request.app.url_for(request.endpoint))
    # return json(exception.errors(), status=200)
