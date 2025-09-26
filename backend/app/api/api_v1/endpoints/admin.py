"""
管理后台API端点
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/stats", summary="获取统计信息")
async def get_admin_stats():
    """获取管理后台统计信息 - 待实现"""
    return {"message": "管理后台统计功能待实现"}


@router.get("/logs", summary="获取系统日志")
async def get_system_logs():
    """获取系统日志 - 待实现"""
    return {"message": "系统日志功能待实现"}