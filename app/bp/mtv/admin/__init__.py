# Author: Q
# Date:   2023-4-8
# Desc:   后台管理蓝图

from sanic import Blueprint
from .index import AdminIndexView, AdminTestView

admin_bp = Blueprint("admin", url_prefix="/admin")

admin_bp.add_route(AdminIndexView.as_view(), "/index", name="index")
admin_bp.add_route(AdminTestView.as_view(), "/test", name="test")

