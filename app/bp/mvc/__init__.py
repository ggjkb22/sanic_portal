# Author: Q
# Date:   2023-5-26
# Desc:   MVC蓝图组

from sanic import Blueprint
from app.exception import register_mvc_error_handler
from app.extends import register_session_extends
from .auth import auth_bp
from .admin import admin_bp

mvc = Blueprint.group(auth_bp, admin_bp, url_prefix="/mvc")

# 注册MTV蓝图组全局错误验证处理器
register_mvc_error_handler(mvc)

# 将sanic_session注册到应用中(存储使用redis)
# 这个注册必须要在csrf中间件之前执行,因为csrf依赖于sanic_session
register_session_extends(mvc)

# 注册中间件(暂无)
