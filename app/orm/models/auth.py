# Author: Q
# Date:   2023-3-23
# Desc:   用户认证模块数据库模型

from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from .base import AbstractPKModel


class User(AbstractPKModel):
    __tablename__ = "test_user"

    name = Column(String(30))
    full_name = Column(String(60))

    addresses = relationship("Address", back_populates="user")


class Address(AbstractPKModel):
    __tablename__ = "test_address"

    email_address = Column(String(), nullable=True)




