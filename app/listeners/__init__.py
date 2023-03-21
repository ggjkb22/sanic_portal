# Author: Q
# Date:   2023-3-20
# Desc:   监听器注册文件,将所有的监听器注册到 app 中

from sanic import Sanic
from .selector_event import set_win_async_select_event


def register_listener(app: Sanic):
    """注册监听器"""
    app.register_listener(set_win_async_select_event, "main_process_start")
