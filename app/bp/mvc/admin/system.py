# Author: Q
# Date:   2023-5-26
# Desc:   后台系统配置相关视图函数


from sanic import Request, json
from sanic.views import HTTPMethodView
from tortoise.transactions import in_transaction
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.system import SystemSetting
from app.orm.models.auth import User
from app.verify.form.admin.system import SystemAuthSettingForm
from app.tools.state_check.permission_check import hplus_menu_permission_check


__all__ = ("SystemAuthSettingsView", "CacheClearView")


class SystemAuthSettingsView(HTTPMethodView):
    """系统设置下的认证配置视图"""
    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "认证配置修改成功"
        }

    async def get(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        settings = await SystemSetting.get_or_init_settings_sql()
        temp_ctx = {
            "request": request,
            "settings": settings,
        }
        return await jinja2_async_render("hplus/admin/system/system_auth_modify.html", ctx=temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 验证表单
        success, data = SystemAuthSettingForm.validate_sanic_form(request)
        if not success:
            self.res_json["status_code"] = 406
            self.res_json["message"] = "表单验证失败"
            self.res_json["errors"] = data
            return json(self.res_json)
        # 更新认证配置
        data = data.dict()
        async with in_transaction() as connection:
            await SystemSetting.update_settings(**data)
        return json(self.res_json)


class CacheClearView(HTTPMethodView):
    """清空缓存视图"""
    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "系统缓存清空成功"
        }

    async def post(self, request: Request):
        # 登录状态验证
        current_user_id = await login_check(request)
        # 用户权限检查
        current_user = await User.get_or_none(pk=current_user_id)
        await hplus_menu_permission_check(current_user, request.path)
        # 清空redis的缓存db
        try:
            await request.app.ctx.cache_redis.flushdb()
        except Exception as e:
            self.res_json["status_code"] = 406
            self.res_json["errors"] = "系统缓存清空失败"
        finally:
            return json(self.res_json)


