# Author: Q
# Date:   2023-3-17
# Desc:   异步jinja2模板装饰器

from jinja2 import Environment, PackageLoader, select_autoescape, FileSystemLoader
from functools import wraps, lru_cache
from sanic.response import html
from app.conf import get_config

__all__ = [
    "AsyncJinja2",
] 

custom_config = get_config()

# 从指定的文件系统目录中加载模板
loader = FileSystemLoader(custom_config.CUSTOM_JINJA2_TEM_PATH)
# 配置
env = Environment(
    loader=loader,
    autoescape=select_autoescape(custom_config.CUSTOM_JINJA2_TEM_FORMAT),
    enable_async=True
)
 

class AsyncJinja2:
    """异步jinja2"""
    def __init__(self):
        # 获取全局配置
        self.custom_config = get_config()
        # 从指定的文件系统目录中加载模板
        self.loader = FileSystemLoader(self.custom_config.CUSTOM_JINJA2_TEM_PATH)
        # 配置
        self.env = Environment(
            loader=self.loader,
            autoescape=select_autoescape(self.custom_config.CUSTOM_JINJA2_TEM_FORMAT),
            enable_async=True
        )

    # 视图模板装饰器
    # @staticmethod
    def template(self, template_name):
        def wrapper(func):
            @wraps(func)
            async def inner(request, *args, **kwargs):
                template = self.env.get_template(template_name)  # 获取模板
                content = await func(request, *args, **kwargs)  # 获取视图返回值
                return html(await template.render_async(content))
            return inner
        return wrapper
    
    # 类视图模板装饰器
    # def cls_template(self, template_name):
    #     def wrapper(func):
    #         @wraps(func)
    #         async def inner(inner_self, request, *args, **kwargs):
    #             template = self.env.get_template(template_name)  # 获取模板
    #             content = await func(inner_self, request, *args, **kwargs)  # 获取视图返回值
    #             return html(await template.render_async(content))
    #         return inner
    #     return wrapper

@lru_cache
def get_async_jinja2_decorate():
    """返回jinja2异步模板装饰器"""
    return AsyncJinja2()
