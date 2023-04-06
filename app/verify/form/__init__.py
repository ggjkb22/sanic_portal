# Author: Q
# Date:   2023-4-4
# Desc:   表单验证

from pydantic import BaseModel


class FormBaseModel(BaseModel):
    """用于解析sanic表单的pydantic基础类"""
    
    pass