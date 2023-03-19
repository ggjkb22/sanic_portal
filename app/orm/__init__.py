# Author: Q
# Date:   2023-3-19
# Desc:   定义ORM的连接字符串及其基础配置

from app.conf import get_config
from sqlalchemy.ext.asyncio import create_async_engine


custom_config = get_config()

bind = create_async_engine(custom_config.CUSTOM_MYSQL_BIND,echo=custom_config.CUSTOM_MYSQL_ECHO)
