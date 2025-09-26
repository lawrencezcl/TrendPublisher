"""
热点相关数据模型
"""
from sqlalchemy import Column, String, Integer, Text, JSON, Enum, DECIMAL, Boolean
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class SentimentType(enum.Enum):
    """情感类型枚举"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class HotspotStatus(enum.Enum):
    """热点状态枚举"""
    ACTIVE = "active"
    EXPIRED = "expired"
    HIDDEN = "hidden"


class Hotspot(BaseModel):
    """热点模型"""
    
    __tablename__ = "hotspots"
    
    title = Column(String(500), nullable=False)
    source = Column(String(100), nullable=False, index=True)
    source_url = Column(String(1000))
    hot_value = Column(Integer, default=0)
    ai_relevance_score = Column(DECIMAL(3, 2), default=0.0)
    sentiment = Column(Enum(SentimentType), default=SentimentType.NEUTRAL)
    tags = Column(JSON)
    summary = Column(Text)
    keywords = Column(JSON)
    status = Column(Enum(HotspotStatus), default=HotspotStatus.ACTIVE, index=True)
    is_bookmarked = Column(Boolean, default=False)
    view_count = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Hotspot(title='{self.title[:50]}...', source='{self.source}')>"


class HotspotDetail(BaseModel):
    """热点详情模型"""
    
    __tablename__ = "hotspot_details"
    
    hotspot_id = Column(Integer, nullable=False, index=True)
    content = Column(Text)
    images = Column(JSON)  # 图片URL列表
    meta_data = Column("metadata_json", JSON)  # 其他元数据
    
    def __repr__(self):
        return f"<HotspotDetail(hotspot_id={self.hotspot_id})>"