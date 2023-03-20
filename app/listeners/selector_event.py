# Author: Q
# Date:   2023-3-20
# Desc:   监听器注册文件,将所有的监听器注册到 app 中

import sys
import asyncio
from sanic import Sanic


# 下面这个办法是没有作用的,使用linux 的 ulimit -n num 来调整最大文件句柄可能会有用
async def set_win_async_select_event(app: Sanic):
    """使用WindowsSelectorEventLoopPolicy策略来配置事件循环
    用于避免ValueError: too many file descriptors in select()错误
    """
    # 检测当前系统
    if sys.platform == "win32":
        print("检测到当前为windows环境,使用LOCP事件循环!")
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

