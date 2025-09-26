"""
热点管理API端点
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/", summary="获取热点列表")
async def get_hotspots():
    """获取热点列表 - 待实现"""
    return {"message": "热点列表功能待实现"}


@router.get("/{hotspot_id}", summary="获取热点详情")
async def get_hotspot(hotspot_id: int):
    """获取热点详情 - 待实现"""
    return {"message": f"热点详情功能待实现，ID: {hotspot_id}"}