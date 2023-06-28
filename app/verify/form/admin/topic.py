# Author: Q
# Date:   2023-6-27
# Desc:   后台子站表单验证


from typing import Set, List, Optional
from pydantic import Field, validator, Json, constr
from app.verify import SanicVerifyBaseModel
from app.verify.utils_validates import validate_prefix_regexp, validate_external_link, validate_topic_text

__all__ = ("TopicAddForm", )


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
    have_topic_text: bool = Field(default=False, description="栏目本身是否有内容")
    topic_text: Optional[str] = Field(default=None, description="栏目本身内容")
    custom_topic_text_template: Optional[str] = Field(default=None, description="栏目本身内容的前端渲染模板")
    attachment_images: Optional[Json[List[constr(strip_whitespace=True, min_length=1, max_length=600)]]] = Field(
        default=None, description="封面图")
    attachment_videos: Optional[Json[List[constr(strip_whitespace=True, min_length=1, max_length=600)]]] = Field(
        default=None, description="视频")
    attachment_files: Optional[Json[List[constr(strip_whitespace=True, min_length=1, max_length=600)]]] = Field(
        default=None, description="附件")

    _validate_prefix_regexp = validator("prefix_path", allow_reuse=True)(validate_prefix_regexp)
    _validate_external_link = validator("external_link", allow_reuse=True, always=True)(validate_external_link)
    _validate_topic_text = validator("topic_text", allow_reuse=True, always=True)(validate_topic_text)
