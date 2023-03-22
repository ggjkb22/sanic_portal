# Author: Q
# Date:   2023-3-22
# Desc:   自定义异常类汇总

from sanic import Sanic
from .csrf_exception import MtvCsrfValidateException

def register_error_handler(app: Sanic):
    app.error_handler.add(MtvCsrfValidateException, MtvCsrfValidateException.error_handler)
