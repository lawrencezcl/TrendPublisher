"""
内容管理API端点
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/", summary="获取内容列表")
async def get_contents():
    """获取内容列表 - 待实现"""
    return {"message": "内容列表功能待实现"}


@router.post("/generate", summary="生成AI内容")
async def generate_content():
    """生成AI内容 - 待实现"""
    return {"message": "AI内容生成功能待实现"}