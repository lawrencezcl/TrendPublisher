#!/usr/bin/env python3
"""
数据库初始化和管理脚本
"""
import asyncio
import os
import sys
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

from app.core.config import settings
from app.core.database import engine, Base
from app.models import *  # 导入所有模型
from app.services.user_service import UserService
from app.schemas.user import UserCreate
from sqlalchemy.orm import sessionmaker
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_tables():
    """创建所有表"""
    try:
        logger.info("开始创建数据库表...")
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表创建成功!")
    except Exception as e:
        logger.error(f"创建数据库表失败: {e}")
        raise


def drop_tables():
    """删除所有表"""
    try:
        logger.info("开始删除数据库表...")
        Base.metadata.drop_all(bind=engine)
        logger.info("数据库表删除成功!")
    except Exception as e:
        logger.error(f"删除数据库表失败: {e}")
        raise


async def create_default_user():
    """创建默认管理员用户"""
    try:
        logger.info("开始创建默认管理员用户...")
        
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        user_service = UserService(db)
        
        # 检查是否已存在管理员用户
        existing_user = await user_service.get_user_by_username("admin")
        if existing_user:
            logger.info("管理员用户已存在，跳过创建")
            return
        
        # 创建管理员用户
        admin_user = UserCreate(
            username="admin",
            email="admin@trendpublisher.com",
            password="admin123",
            full_name="系统管理员"
        )
        
        created_user = await user_service.create_user(admin_user)
        # 设置为超级用户
        created_user.is_superuser = True
        db.commit()
        
        logger.info(f"默认管理员用户创建成功: {created_user.username}")
        
    except Exception as e:
        logger.error(f"创建默认用户失败: {e}")
        raise
    finally:
        db.close()


def init_database():
    """初始化数据库"""
    logger.info("开始初始化数据库...")
    
    # 创建表
    create_tables()
    
    # 创建默认用户
    asyncio.run(create_default_user())
    
    logger.info("数据库初始化完成!")


def reset_database():
    """重置数据库"""
    logger.info("开始重置数据库...")
    
    # 删除所有表
    drop_tables()
    
    # 重新初始化
    init_database()
    
    logger.info("数据库重置完成!")


def check_database_connection():
    """检查数据库连接"""
    try:
        logger.info("检查数据库连接...")
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            logger.info("数据库连接正常!")
            return True
    except Exception as e:
        logger.error(f"数据库连接失败: {e}")
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="数据库管理工具")
    parser.add_argument(
        "action",
        choices=["init", "reset", "create-tables", "drop-tables", "check"],
        help="执行的操作"
    )
    
    args = parser.parse_args()
    
    try:
        if args.action == "init":
            init_database()
        elif args.action == "reset":
            reset_database()
        elif args.action == "create-tables":
            create_tables()
        elif args.action == "drop-tables":
            drop_tables()
        elif args.action == "check":
            check_database_connection()
    except Exception as e:
        logger.error(f"操作失败: {e}")
        sys.exit(1)