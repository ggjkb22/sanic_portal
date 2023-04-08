# Author: Q
# Date:   2023-4-4
# Desc:   表单验证

from typing import TypeVar, Type
from copy import deepcopy
from pydantic import BaseModel, ValidationError
from sanic.request import RequestParameters

# 用于注解,表示FormBaseModel类或其实例
FormModel = TypeVar("FormModel", bound="FormBaseModel")


class SanicBaseModel(BaseModel):
    """可用于解析sanic表单的pydantic基础类"""
    @classmethod
    def parse_sanic_form(cls: Type[FormModel], sanic_form: RequestParameters) -> FormModel:
        """解析sanic的form"""
        temp_form = deepcopy(sanic_form)
        try:
            result = cls(**sanic_form)
        except ValidationError as e:
            for err in e.errors():
                if err["type"].startswith("type_error"):
                    temp_form[err["loc"][0]] = sanic_form.get(err["loc"][0])
            return cls(**temp_form)
        else:
            return result

    class Config:
        error_msg_templates = {
            "value_error.email": "无效的邮箱地址"
        }
