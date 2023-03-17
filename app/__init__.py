# Author: Q
# Date:   2023-3-17
# Desc:   App文件,用于Sanic实例的初始化与配置

from sanic import Sanic
from .conf import get_config

# 获取定制的配置
custom_config = get_config()

# 初始化 Sanic 实例
app = Sanic(name="Sanic_Portal",config=custom_config)
