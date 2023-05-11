# Author: Q
# Date:   2023-5-3
# Desc:   后台系统相关视图函数

from sanic import Request, json
from sanic.views import HTTPMethodView
from tortoise.transactions import in_transaction
from app.tools.template import jinja2_async_render
from app.tools.state_check.login_state import login_check
from app.orm.models.system import SystemSetting
from app.verify.form.admin.system import SystemAuthSettingForm

__all__ = ("SystemSettingsMenuView", "SystemAuthSettingsView")

# 用于返回给dwz框架用于前端显示的json汇总
res_json = {
    "statusCode": "200",
    "message": "",
    "navTabId": "",
    "reloadMethod": "",
    "rel": "",
    "callbackType": "",
    "forwardUrl": "",
    "confirmMsg": "",
    "errorMsg": ""
}


class SystemSettingsMenuView(HTTPMethodView):
    """管理界面系统设置侧边栏菜单视图"""

    async def post(self, request: Request):
        # 登录状态验证
        await login_check(request)
        temp_ctx = {
            "request": request,
        }
        return await jinja2_async_render("admin/system/system_menu.html", temp_ctx)


class SystemAuthSettingsView(HTTPMethodView):
    """系统设置下的认证配置视图"""
    def __init__(self):
        self.res_json = res_json.copy()
        self.res_json["message"] = "认证配置修改成功"
        self.res_json["callbackType"] = "closeCurrent"

    async def get(self, request: Request):
        # 登录状态验证
        await login_check(request)
        # 从sql获取系统配置
        settings = await SystemSetting.get_or_init_settings_sql()
        temp_ctx = {
            "request": request,
            "settings": settings,
        }
        return await jinja2_async_render("admin/system/system_auth_modify.html", temp_ctx)

    async def post(self, request: Request):
        # 登录状态验证
        await login_check(request)
        # 验证表单
        success, data = SystemAuthSettingForm.validate_sanic_form(request)
        if not success:
            self.res_json["statusCode"] = "406"
            self.res_json["message"] = "表单验证失败"
            self.res_json["validateError"] = data
            return json(self.res_json)
        # 更新认证配置
        async with in_transaction() as connection:
            data = data.dict()
            await SystemSetting.update_settings(**data)
        return json(self.res_json)



