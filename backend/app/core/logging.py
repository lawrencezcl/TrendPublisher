"""
日志配置模块
"""
import logging
import sys
from pathlib import Path
from typing import Dict, Any

from pythonjsonlogger import jsonlogger

from app.core.config import settings


def setup_logging() -> Dict[str, logging.Logger]:
    """
    设置应用日志配置
    
    Returns:
        日志器字典
    """
    # 创建logs目录
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # 基础日志格式
    log_format = "%(asctime)s %(name)s %(levelname)s %(message)s"
    
    # JSON日志格式
    json_formatter = jsonlogger.JsonFormatter(
        fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # 普通格式化器
    formatter = logging.Formatter(log_format, datefmt="%Y-%m-%d %H:%M:%S")
    
    # 配置根日志器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # 清除现有处理器
    root_logger.handlers.clear()
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # 文件处理器
    file_handler = logging.FileHandler(log_dir / "app.log", encoding="utf-8")
    file_handler.setFormatter(json_formatter)
    root_logger.addHandler(file_handler)
    
    # 业务日志器
    business_logger = logging.getLogger("business")
    business_handler = logging.FileHandler(log_dir / "business.log", encoding="utf-8")
    business_handler.setFormatter(json_formatter)
    business_logger.addHandler(business_handler)
    business_logger.setLevel(logging.INFO)
    
    # API调用日志器
    api_logger = logging.getLogger("api_calls")
    api_handler = logging.FileHandler(log_dir / "api_calls.log", encoding="utf-8")
    api_handler.setFormatter(json_formatter)
    api_logger.addHandler(api_handler)
    api_logger.setLevel(logging.INFO)
    
    # 错误日志器
    error_logger = logging.getLogger("errors")
    error_handler = logging.FileHandler(log_dir / "errors.log", encoding="utf-8")
    error_handler.setFormatter(json_formatter)
    error_logger.addHandler(error_handler)
    error_logger.setLevel(logging.ERROR)
    
    return {
        "root": root_logger,
        "business": business_logger,
        "api_calls": api_logger,
        "errors": error_logger,
    }


# 初始化日志
loggers = setup_logging()

# 导出常用日志器
logger = loggers["root"]
business_logger = loggers["business"]
api_logger = loggers["api_calls"]
error_logger = loggers["errors"]