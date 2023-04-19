from typing import Optional, List, Union, Set, Dict
from datetime import datetime
from pydantic import Field, EmailStr, validator
from pydantic.errors import PydanticValueError
from .form import SanicFormBaseModel
from app.exception.custom_err import XssProtectError
import asyncio


class LoginForm(SanicFormBaseModel):
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    password: str = Field(..., min_length=8, max_length=16, description="密码")
    captcha: str = Field(..., min_length=4, max_length=4, description="验证码")

    # @validator("captcha", pre=True)
    # async def tttt(cls, v):
    #     await asyncio.sleep(2)
    #     print("测试成功")
    #     raise XssProtectError(_hello="你好")
