# Author: Q
# Date:   2023-6-27
# Desc:   站点是否存在检查

from sanic.exceptions import NotFound
from app.orm.models.cms.subsite import SubSite


async def subsite_exists_check(prefix_path: str) -> SubSite:
    """检查站点是否存在"""
    subsite = await SubSite.get_or_none(prefix_path=prefix_path)
    if subsite is None:
        raise NotFound("未找到该站点")
    return subsite