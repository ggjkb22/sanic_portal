# Author: Q
# Date:   2023-4-8
# Desc:   后台管理蓝图

from sanic import Blueprint
from .system import *
from .index import *
from .user import *
from .role import *
from .subsite import *

admin_bp = Blueprint("admin", url_prefix="/admin")

# 注册蓝图路由
# 首页(站点管理选择)
admin_bp.add_route(AdminSelectIndexView.as_view(), "/select/index", name="select_index")

# 全站管理后台首页
admin_bp.add_route(AdminAmIndexView.as_view(), "/am/index", name="am_index")
admin_bp.add_route(AdminAmIndexWelcomeView.as_view(), "/am/welcome", name="am_welcome")

# 用户
admin_bp.add_route(UserPswExpiredView.as_view(), "/user/psw/expired/modify", name="user_psw_expired_modify")
admin_bp.add_route(UserTableView.as_view(), "/user/table", name="user_table")
admin_bp.add_route(UsersDataView.as_view(), "/user/data", name="user_data")
admin_bp.add_route(UserAddView.as_view(), "/user/add", name="user_add")
admin_bp.add_route(UserDelView.as_view(), "/user/del", name="user_del")
admin_bp.add_route(UserModifyView.as_view(), "/user/modify", name="user_modify")
admin_bp.add_route(UserAdminModifyView.as_view(), "/user/admin/modify", name="user_admin_modify")
# admin_bp.add_route(UserInfoModifyView.as_view(), "/user/info/modify", name="user_info_modify")
admin_bp.add_route(UserInfoAdminModifyView.as_view(), "/user/info/admin/modify", name="user_info_admin_modify")
admin_bp.add_route(UserPswModifyView.as_view(), "/user/psw/modify", name="user_psw_modify")
admin_bp.add_route(UserPswAdminModifyView.as_view(), "/user/psw/admin/modify", name="user_psw_admin_modify")

# 角色
admin_bp.add_route(RoleTableView.as_view(), "/role/table", name="role_table")
admin_bp.add_route(RolesDataView.as_view(), "/role/data", name="role_data")
admin_bp.add_route(RoleAddView.as_view(), "/role/add", name="role_add")
admin_bp.add_route(RoleDelView.as_view(), "/role/del", name="role_del")
admin_bp.add_route(RoleModifyView.as_view(), "/role/modify", name="role_modify")

# 子站
admin_bp.add_route(SubSiteTableView.as_view(), "/subsite/table", name="subsite_table")
admin_bp.add_route(SubSitesDataView.as_view(), "/subsite/data", name="subsite_data")
admin_bp.add_route(SubSiteAddView.as_view(), "/subsite/add", name="subsite_add")
admin_bp.add_route(SubSiteDelView.as_view(), "/subsite/del", name="subsite_del")
admin_bp.add_route(SubSiteModifyView.as_view(), "/subsite/modify", name="subsite_modify")
admin_bp.add_route(SubSitesCanEnterDataView.as_view(), "/subsite/canenter/data", name="subsite_can_enter_data")
# 子站管理后台首页
admin_bp.add_route(SubSiteIndexView.as_view(), "/subsite/<prefix:slug>/index", name="subsite_index")
admin_bp.add_route(SubSiteIndexWelcomeView.as_view(), "/subsite/<prefix:slug>/welcome", name="subsite_welcome")
# 子站栏目管理
admin_bp.add_route(TopicTableView.as_view(), "/<subsite_prefix:slug>/topic/table", name="subsite_topic_table")
admin_bp.add_route(TopicsDataView.as_view(), "/<subsite_prefix:slug>/topic/data", name="subsite_topic_data")
admin_bp.add_route(TopicAddView.as_view(), "/<subsite_prefix:slug>/topic/add", name="subsite_topic_add")


# 系统设置
admin_bp.add_route(SystemAuthSettingsView.as_view(), "/system/auth/modify", name="system_auth_modify")
# 清空缓存
admin_bp.add_route(CacheClearView.as_view(), "/system/cache/clear", name="system_cache_clear")
