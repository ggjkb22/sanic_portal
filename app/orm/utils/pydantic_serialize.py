# Author: Q
# Date:   2023-4-5
# Desc:   tortoise-orm通过pydantic进行序列化

from typing import TypeVar, Type, Dict, Union
from tortoise.contrib.pydantic import pydantic_model_creator, pydantic_queryset_creator
from tortoise.models import Model
from tortoise.queryset import QuerySet


TModel = TypeVar('TModel', bound='Model')


class TOrmSerialize:
    """tortoise-orm通过pydantic进行序列化"""
    def __init__(self, t_model: Type['TModel']):
        # 将ORM模型转为Pydantic模型
        self.tem_pydantic_model = pydantic_model_creator(t_model)   
        self.tem_pydantic_queryset = pydantic_queryset_creator(t_model)

    async def from_torm_instance(self, instance: TModel, return_type: str="dict") -> Union[Dict, str]:
        """对一个模型实例进行序列化"""
        result = await self.tem_pydantic_model.from_tortoise_orm(instance)
        if return_type == "dict":
            return result.dict()
        return result.json()
    
    async def from_torm_queryset(self, queryset: QuerySet, return_type: str="dict") -> Union[Dict, str]:
        """对一个模型QuerySet进行序列化"""
        result = await self.tem_pydantic_queryset.from_queryset(queryset)
        if return_type == "dict":
            return result.dict()
        return result.json()





