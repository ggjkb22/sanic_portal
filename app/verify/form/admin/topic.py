# Author: Q
# Date:   2023-6-27
# Desc:   后台子站表单验证


from typing import Set, Optional
from pydantic import Field, validator, Json
from app.verify import SanicVerifyBaseModel
from app.verify.utils_validates import validate_prefix_regexp

__all__ = ()


class TopicAddForm(SanicVerifyBaseModel):
    """站点栏目添加表单"""
    parent: Optional[int] = Field(default=None, gt=1, description="父栏目ID")
    name: str = Field(default=..., min_length=1, max_length=160, description="栏目名称")
    prefix_path: str = Field(default=..., min_length=1, max_length=320, description="栏目路径前缀")
    description: Optional[str] = Field(default=None, max_length=500, description='备注')
    sort_num: int = Field(default=1, ge=1, le=9999, description="排序顺序")
    have_external_link: bool = Field(default=False, description="是否存在外链")
    external_link: Optional[str] = Field(default=None, description="外部链接")
    custom_topic_template: Optional[str] = Field(default=None, description="栏目所属内容的前端渲染模板")
    have_text: bool = Field(default=False, description="栏目本身是否有内容")
    custom_topic_text_template: Optional[str] = Field(default=None, description="栏目本身内容的前端渲染模板")

    _validate_prefix_regexp = validator("prefix_path", allow_reuse=True)(validate_prefix_regexp)
