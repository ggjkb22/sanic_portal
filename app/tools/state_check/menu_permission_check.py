# Author: Q
# Date:   2023-5-17
# Desc:   菜单权限检查


from app.orm.models.auth import User


async def menu_permission_check(user: User, menu_permission_code: str) -> bool:
    """菜单权限检查"""
    # 获取用户权限
    menu_permissions = await user.auto_get_menu_permissions()
    return menu_permission_code in menu_permissions
