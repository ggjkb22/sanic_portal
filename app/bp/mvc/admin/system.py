# Author: Q
# Date:   2023-5.26
# Desc:   后台系统配置相关视图函数


from sanic import Request, json
from sanic.views import HTTPMethodView
from tortoise.transactions import in_transaction
from app.tools.template import jinja2_async_render
from app.orm.models.system import SystemSetting
from app.verify.form.admin.system import SystemAuthSettingForm


__all__ = ("SystemAuthSettingsView",)


class SystemAuthSettingsView(HTTPMethodView):
    """系统设置下的认证配置视图"""
    def __init__(self):
        self.res_json = {
            "status_code": 200,
            "message": "认证配置修改成功"
        }

    async def get(self, request: Request):
        settings = await SystemSetting.get_or_init_settings_sql()
        temp_ctx = {
            "request": request,
            "settings": settings,
        }
        return await jinja2_async_render("hplus/admin/system/system_auth_modify.html", ctx=temp_ctx)

    async def post(self, request: Request):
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


