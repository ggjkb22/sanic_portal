# Author: Q
# Date:   2023-4-16
# Desc:   异步队列

from arq.connections import RedisSettings
from app.conf import get_config


custom_config = get_config()

arq_redis_settings = RedisSettings(host=custom_config.CUSTOM_REDIS_HOST,
                                   password=custom_config.CUSTOM_REDIS_PSW,
                                   port=custom_config.CUSTOM_REDIS_PORT,
                                   database=custom_config.CUSTOM_REDIS_DB_ENUM.arq_work_db.value)