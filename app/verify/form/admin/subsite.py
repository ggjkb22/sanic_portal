# Author: Q
# Date:   2023-6-14
# Desc:   后台子站表单验证


from typing import Set, Optional
from pydantic import Field, conint, validator
from app.verify import SanicVerifyBaseModel
from app.verify.utils_validates import validate_prefix_regexp

__all__ = ("SubSiteAddForm", "SubSiteDelForm", "SubSiteModifyForm")


class SubSiteAddForm(SanicVerifyBaseModel):
    """子站添加表单"""
    name: str = Field(default=..., min_length=1, max_length=80, description="站点名称")
    prefix_path: str = Field(default=..., min_length=1, max_length=160, description="站点路径前缀")
    description: Optional[str] = Field(default=None, max_length=500, description='备注')
    sort_num: int = Field(default=1, ge=1, le=9999, description="排序顺序")
    recycled_delete_days: int = Field(default=30, ge=1, le=90, description="回收站定期清理时间")  # 单位:天

    _validate_prefix_regexp = validator("prefix_path", allow_reuse=True)(validate_prefix_regexp)


class SubSiteDelForm(SanicVerifyBaseModel):
    """子站删除表单"""
    subsite_ids: Set[conint(gt=0)] = Field(default=..., description="所选的站点ID")


class SubSiteModifyForm(SanicVerifyBaseModel):
    """
    子站修改表单
    """
    subsite_id: int = Field(default=..., gt=0, description="所选的站点ID")
    name: str = Field(default=..., min_length=1, max_length=80, description="站点名称")
    prefix_path: str = Field(default=..., min_length=1, max_length=160, description="站点路径前缀")
    description: Optional[str] = Field(default=None, max_length=500, description='备注')
    sort_num: int = Field(default=1, ge=1, le=9999, description="排序顺序")
    recycled_delete_days: int = Field(default=30, ge=1, le=90, description="回收站定期清理时间")  # 单位:天

    _validate_prefix_regexp = validator("prefix_path", allow_reuse=True)(validate_prefix_regexp)

