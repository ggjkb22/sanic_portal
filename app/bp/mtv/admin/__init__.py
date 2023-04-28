# Author: Q
# Date:   2023-4-8
# Desc:   后台管理蓝图

from sanic import Blueprint
from .index import AdminIndexView
from .user import UserTableView, UserAddView

admin_bp = Blueprint("admin", url_prefix="/admin")

admin_bp.add_route(AdminIndexView.as_view(), "/index", name="index")
admin_bp.add_route(UserTableView.as_view(), "/user/table", name="user_table")
admin_bp.add_route(UserAddView.as_view(), "/user/add", name="user_add")
