# Author: Q
# Date:   2023-3-17
# Desc:   jinja2模板装饰器

from jinja2 import Environment, PackageLoader, select_autoescape, FileSystemLoader
from functools import wraps
from sanic.response import html
from app.conf import get_config
 
custom_config = get_config()

# 从指定的文件系统目录中加载模板
loader = FileSystemLoader(custom_config.CUSTOM_JINJA2_TEM_PATH)
# 配置
env = Environment(
    loader=loader,
    autoescape=select_autoescape(custom_config.CUSTOM_JINJA2_TEM_FORMAT),
    enable_async=True
)
 
 
class Lem:
    @staticmethod
    def template(template_name):
        def wrapper(func):
            @wraps(func)
            async def inner(request, *args, **kwargs):
                template = env.get_template(template_name)
                content = await func(request, *args, **kwargs)  # 注意视图函数是异步的需要await
                return html(await template.render_async(content))
 
            return inner
 
        return wrapper