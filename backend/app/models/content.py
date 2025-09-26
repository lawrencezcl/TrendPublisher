"""
内容相关数据模型
"""
from sqlalchemy import Column, String, Integer, Text, JSON, Enum, Boolean, ForeignKey
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class ContentType(enum.Enum):
    """内容类型枚举"""
    SHORT_TEXT = "short_text"
    LONG_TEXT = "long_text"
    IMAGE = "image"
    VIDEO = "video"


class ContentStatus(enum.Enum):
    """内容状态枚举"""
    DRAFT = "draft"
    GENERATED = "generated"
    REVIEWED = "reviewed"
    PUBLISHED = "published"
    FAILED = "failed"


class AIProvider(enum.Enum):
    """AI提供商枚举"""
    QWEN = "qwen"
    DOUBAO = "doubao"
    WANX = "wanx"


class Content(BaseModel):
    """生成内容模型"""
    
    __tablename__ = "contents"
    
    hotspot_id = Column(Integer, ForeignKey("hotspots.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    content_type = Column(Enum(ContentType), nullable=False)
    text_content = Column(Text)
    images = Column(JSON)  # 图片URL列表
    video_url = Column(String(1000))
    meta_data = Column("metadata_json", JSON)  # 生成参数等元数据
    ai_provider = Column(Enum(AIProvider))
    generation_prompt = Column(Text)
    status = Column(Enum(ContentStatus), default=ContentStatus.DRAFT, index=True)
    safety_check_result = Column(JSON)  # 安全检查结果
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 关系
    hotspot = relationship("Hotspot", backref="contents")
    user = relationship("User", backref="contents")
    
    def __repr__(self):
        return f"<Content(title='{self.title[:50]}...', type='{self.content_type.value}')>"


class PublishRecord(BaseModel):
    """发布记录模型"""
    
    __tablename__ = "publish_records"
    
    content_id = Column(Integer, ForeignKey("contents.id"), nullable=False, index=True)
    platform = Column(String(50), nullable=False, index=True)
    platform_post_id = Column(String(200))  # 平台返回的文章ID
    status = Column(String(20), nullable=False, index=True)  # success, failed, pending
    publish_url = Column(String(1000))
    error_message = Column(Text)
    publish_data = Column(JSON)  # 发布时的数据
    response_data = Column(JSON)  # 平台返回的数据
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 关系
    content = relationship("Content", backref="publish_records")
    user = relationship("User", backref="publish_records")
    
    def __repr__(self):
        return f"<PublishRecord(platform='{self.platform}', status='{self.status}')>"