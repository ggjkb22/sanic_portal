# Author: Q
# Date:   2023-6-15
# Desc:   数据存在关联异常处理

from sanic import Request, json
from tortoise.exceptions import IntegrityError
from app.tools.template import jinja2_async_render


async def integrity_mvc_error_handler(request: Request, exception: IntegrityError):
    """数据存在关联异常处理函数"""
    msg = "与其他数据存在关联，需先删除相关联的数据！"
    if request.method == "GET":
        response = await jinja2_async_render("hplus/admin/layer_iframe_warning.html", {"warn_msg": msg})
    else:
        response = json({"status_code": 403, "message": msg})
    return response