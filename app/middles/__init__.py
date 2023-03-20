# Author: Q
# Date:   2023-3-19
# Desc:   中间件注册文件,将所有的中间件注册到 app 中

from sanic import Sanic
from .orm_session_middle import inject_session, close_session


def register_middles(app: Sanic):
    """注册中间件"""
    app.register_middleware(inject_session, "request")
    app.register_middleware(close_session, "response")
