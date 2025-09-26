"""
热点相关Pydantic模型
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl

from app.models.hotspot import SentimentType, HotspotStatus


class HotspotBase(BaseModel):
    """热点基础模型"""
    title: str = Field(..., max_length=500)
    source: str = Field(..., max_length=100)
    source_url: Optional[HttpUrl] = None
    hot_value: int = Field(default=0, ge=0)
    summary: Optional[str] = None
    tags: Optional[List[str]] = None
    keywords: Optional[List[str]] = None


class HotspotCreate(HotspotBase):
    """创建热点模型"""
    ai_relevance_score: Optional[float] = Field(default=0.0, ge=0.0, le=1.0)
    sentiment: Optional[SentimentType] = SentimentType.NEUTRAL


class HotspotUpdate(BaseModel):
    """更新热点模型"""
    title: Optional[str] = Field(None, max_length=500)
    hot_value: Optional[int] = Field(None, ge=0)
    summary: Optional[str] = None
    tags: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    status: Optional[HotspotStatus] = None
    is_bookmarked: Optional[bool] = None


class Hotspot(HotspotBase):
    """热点响应模型"""
    id: int
    ai_relevance_score: float
    sentiment: SentimentType
    status: HotspotStatus
    is_bookmarked: bool
    view_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class HotspotList(BaseModel):
    """热点列表响应模型"""
    items: List[Hotspot]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_prev: bool


class HotspotQuery(BaseModel):
    """热点查询参数模型"""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    source: Optional[str] = None
    ai_related: Optional[bool] = None
    status: Optional[HotspotStatus] = None
    sentiment: Optional[SentimentType] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    keyword: Optional[str] = None
    sort_by: Optional[str] = Field(default="created_at", pattern="^(created_at|hot_value|ai_relevance_score)$")
    sort_order: Optional[str] = Field(default="desc", pattern="^(asc|desc)$")


class HotspotDetailResponse(BaseModel):
    """热点详情响应模型"""
    hotspot: Hotspot
    content: Optional[str] = None
    images: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None