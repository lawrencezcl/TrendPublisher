"""
数据模型包初始化
导入所有模型以确保SQLAlchemy能够发现它们
"""
from app.models.base import BaseModel
from app.models.user import User
from app.models.hotspot import Hotspot, HotspotDetail
from app.models.content import Content, PublishRecord

__all__ = [
    "BaseModel",
    "User", 
    "Hotspot",
    "HotspotDetail",
    "Content",
    "PublishRecord",
]