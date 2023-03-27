# Author: Q
# Date:   2023-3-19
# Desc:   中间件注册文件,将所有的中间件注册到 app 中

from sanic import Sanic
from .mtv_csrf import mtv_csrf_protect


def register_middles(app: Sanic):
    """注册中间件
    需要注意中间件的执行顺序
    """
    app.register_middleware(mtv_csrf_protect, "request")
