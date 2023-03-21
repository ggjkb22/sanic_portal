# Author: Q
# Date:   2023-3-17
# Desc:   将第三方拓展同意注册到应用中

from sanic import Sanic
from .session_ext import create_session_redis_pool


def register_extends(app):
    """将第三方拓展同意注册到应用中"""
    # sanic_session
    create_session_redis_pool(app)
