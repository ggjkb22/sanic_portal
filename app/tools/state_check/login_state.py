# Author: Q
# Date:   2023-4-21
# Desc:   登录状态检查

from typing import Tuple, Union
from sanic import Request, redirect, HTTPResponse


async def login_check(request: Request) -> Tuple[bool, Union[HTTPResponse, int]]:
    """登录状态检查"""
    current_user = request.ctx.session.get(request.app.config.CUSTOM_SESSION_CURRENT_USER)
    if current_user is None:
        return False, redirect(request.url_for(request.app.config.CUSTOM_MTV_LOGIN_POINT))
    return True, current_user


async def logout_check(request: Request) -> Tuple[bool, Union[HTTPResponse, None]]:
    """登出状态检查"""
    current_user = request.ctx.session.get(request.app.config.CUSTOM_SESSION_CURRENT_USER)
    if current_user is not None:
        return False, redirect(request.url_for(request.app.config.CUSTOM_MTV_ADMIN_INDEX_POINT))
    return True, None

