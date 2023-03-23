# Author: Q
# Date:   2023-3-23
# Desc:   数据库模型基类

from sqlalchemy import INTEGER, Column, ForeignKey, String
from sqlalchemy.orm import declarative_base, relationship
from app.orm.models import Base


class AbstractPKModel(Base):
    """用于继承的主键的抽象类
    1.当表里所有属性都没设置pk时,默认生成一个 INTEGER 类型的主键
    """
    __abstract__ = True
    id = Column(INTEGER(), primary_key=True)
