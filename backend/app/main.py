"""
FastAPI主应用入口
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import time
import logging
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.redis import init_redis, close_redis
from app.core.logging import logger
from app.api.api_v1.api import api_router

# 创建速率限制器
limiter = Limiter(key_func=get_remote_address)
security = HTTPBearer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    logger.info("应用启动中...")
    await init_redis()
    logger.info("应用启动完成")
    
    yield
    
    # 关闭
    logger.info("应用关闭中...")
    await close_redis()
    logger.info("应用关闭完成")


# 创建FastAPI应用实例
app = FastAPI(
    title="TrendPublisher API",
    description="AI内容发布平台后端API",
    version="1.0.0",
    openapi_url=f"/api/v1/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins if not settings.debug else ["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Process-Time"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"] if settings.debug else ["localhost", "127.0.0.1", "*.yourdomain.com"],
)

# 添加速率限制
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    """添加安全响应头"""
    response = await call_next(request)
    
    # 安全头
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    if not settings.debug:
        response.headers["Content-Security-Policy"] = "default-src 'self'"
    
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """请求日志中间件"""
    start_time = time.time()
    
    # 记录请求信息（脱敏处理）
    client_ip = get_remote_address(request)
    logger.info(
        f"Request: {request.method} {request.url.path} "
        f"from {client_ip}"
    )
    
    response = await call_next(request)
    
    # 计算响应时间
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    # 记录响应信息
    logger.info(
        f"Response: {response.status_code} "
        f"in {process_time:.4f}s"
    )
    
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP异常处理器"""
    # 记录错误但不暴露敏感信息
    logger.error(
        f"HTTP Exception: {exc.status_code} "
        f"for {request.method} {request.url.path}"
    )
    
    # 生产环境不暴露详细错误信息
    detail = exc.detail if settings.debug else "请求处理失败"
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": detail,
            "status_code": exc.status_code,
            "timestamp": int(time.time()),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """通用异常处理器"""
    logger.error(
        f"Unhandled Exception: {type(exc).__name__} "
        f"for {request.method} {request.url.path}",
        exc_info=settings.debug,
    )
    
    # 生产环境不暴露具体错误信息
    message = str(exc) if settings.debug else "服务器内部错误"
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "message": message,
            "status_code": 500,
            "timestamp": int(time.time()),
        },
    )


# 健康检查端点
@app.get("/health")
@limiter.limit(f"{settings.rate_limit_per_minute}/minute")
async def health_check(request: Request):
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "environment": settings.environment,
    }


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "TrendPublisher API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


# 包含API路由
app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )