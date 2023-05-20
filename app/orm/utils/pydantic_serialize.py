# Author: Q
# Date:   2023-4-5
# Desc:   tortoise-orm通过pydantic进行序列化

from typing import TypeVar, Type, Dict, Union, Tuple, Optional
from tortoise.contrib.pydantic.creator import pydantic_model_creator, pydantic_queryset_creator, PydanticMeta
from tortoise.queryset import QuerySet

__all__ = ("t_instance_serialize", "t_queryset_serialize")

TModel = TypeVar('TModel', bound='Model')


async def t_instance_serialize(t_model: Type['TModel'], instance: TModel, *, name: Optional[str] = None,
                               exclude: Tuple[str, ...] = (), include: Tuple[str, ...] = (),
                               computed: Tuple[str, ...] = (), allow_cycles: bool = False,
                               return_type: str = "dict") -> Union[Dict, str]:
    """序列化ORM实例的工厂函数"""
    # 将name参数设置为一个随机值，使每次调用本方法时数据模型的PydanticModel不会冲突
    tem_pydantic_model = pydantic_model_creator(t_model, name=name, include=include, exclude=exclude,
                                                computed=computed, allow_cycles=allow_cycles)
    result = await tem_pydantic_model.from_tortoise_orm(instance)
    if return_type == "dict":
        return result.dict()
    return result.json()


async def t_queryset_serialize(t_model: Type['TModel'], queryset: QuerySet, *, name: Optional[str] = None,
                               exclude: Tuple[str, ...] = (), include: Tuple[str, ...] = (),
                               computed: Tuple[str, ...] = (), allow_cycles: bool = False,
                               return_type: str = "dict") -> Union[Dict, str]:
    """序列化ORM 的queryset的工厂函数"""
    tem_pydantic_queryset = pydantic_queryset_creator(t_model, name=name, include=include, exclude=exclude,
                                                      computed=computed, allow_cycles=allow_cycles)
    result = await tem_pydantic_queryset.from_queryset(queryset)
    if return_type == "dict":
        return result.dict()["__root__"]
    return result.json()
