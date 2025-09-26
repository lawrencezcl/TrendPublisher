"""
API v1路由汇总
"""
from fastapi import APIRouter

from app.api.api_v1.endpoints import auth, users, hotspots, contents, admin

api_router = APIRouter()

# 认证相关路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])

# 用户相关路由
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])

# 热点相关路由
api_router.include_router(hotspots.router, prefix="/hotspots", tags=["热点管理"])

# 内容相关路由
api_router.include_router(contents.router, prefix="/contents", tags=["内容管理"])

# 管理后台路由
api_router.include_router(admin.router, prefix="/admin", tags=["管理后台"])