# Author: Q
# Date:   2023-3-23
# Desc:   用户认证模块数据库模型

from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from .base import AbstractPKModel

__all__ = [
    "User", "Address"
]


class User(AbstractPKModel):
    __tablename__ = "test_user"

    name = Column(String(30))
    full_name = Column(String(60))

    addresses = relationship("Address", back_populates="user", cascade="save-update, merge")


class Address(AbstractPKModel):
    __tablename__ = "test_address"

    email_address = Column(String(60), nullable=True)
    user_id = Column(Integer, ForeignKey("test_user.id", ondelete="CASCADE", onupdate="CASCADE"))

    user = relationship("User", back_populates="addresses")
