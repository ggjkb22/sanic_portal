# Author: Q
# Date:   2023-4-19
# Desc:   MTV模式下的CSRF防御

from uuid import uuid4
from sanic.request import Request
from app.exception.csrf_exception import MtvCsrfValidateException



def generate_csrf_token(request: Request) -> str:
    """生成csrf_token,存储在session中"""
    csrf_token = uuid4().hex
    request.ctx.session["csrf_token"] = csrf_token
    return csrf_token


def validate_csrf_token(request: Request):
    """验证csrf_token"""
    req_form_csrf_token = request.form.get("csrf_token")
    req_session_csrf_token = request.ctx.session.get("csrf_token")
    if req_form_csrf_token is None or req_session_csrf_token is None or req_form_csrf_token != req_session_csrf_token:
        raise MtvCsrfValidateException()


