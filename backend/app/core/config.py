"""
应用配置模块
使用pydantic-settings管理环境变量配置
"""
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """应用配置类"""
    
    # 数据库配置
    mysql_host: str = Field("localhost", env="MYSQL_HOST")
    mysql_port: int = Field(3306, env="MYSQL_PORT")
    mysql_user: str = Field("root", env="MYSQL_USER")
    mysql_password: str = Field("changeme123", env="MYSQL_PASSWORD")
    mysql_database: str = Field("content_platform", env="MYSQL_DATABASE")
    
    # Redis配置
    redis_host: str = Field("localhost", env="REDIS_HOST")
    redis_port: int = Field(6379, env="REDIS_PORT")
    redis_password: Optional[str] = Field(None, env="REDIS_PASSWORD")
    
    # 消息队列配置
    rabbitmq_host: str = Field("localhost", env="RABBITMQ_HOST")
    rabbitmq_port: int = Field(5672, env="RABBITMQ_PORT")
    rabbitmq_user: str = Field("guest", env="RABBITMQ_USER")
    rabbitmq_password: str = Field("guest", env="RABBITMQ_PASSWORD")
    
    # JWT配置
    jwt_secret_key: str = Field("dev_secret_key_at_least_32_chars_long_12345", min_length=32, description="JWT密钥，至少32字符")
    jwt_algorithm: str = Field("HS256", description="JWT算法")
    jwt_access_token_expire_minutes: int = Field(
        10080, ge=1, le=43200, description="JWT过期时间（分钟）"
    )
    
    # 加密配置
    encrypt_key: str = Field("dev_encrypt_key_at_least_32_chars_long_123", min_length=32, description="加密密钥，至少32字符")
    
    # AI API配置
    qwen_api_key: str = Field("dev_qwen_api_key", min_length=10, description="通义千问API密钥")
    doubao_api_key: Optional[str] = Field(None, description="豆包API密钥")
    wanx_api_key: str = Field("dev_wanx_api_key", min_length=10, description="通义万相API密钥")
    
    # 平台API配置
    toutiao_access_token: Optional[str] = Field(None, env="TOUTIAO_ACCESS_TOKEN")
    bilibili_access_token: Optional[str] = Field(None, env="BILIBILI_ACCESS_TOKEN")
    
    # 内容安全API
    aliyun_access_key_id: str = Field("dev_access_key_id", env="ALIYUN_ACCESS_KEY_ID")
    aliyun_access_key_secret: str = Field("dev_access_key_secret", env="ALIYUN_ACCESS_KEY_SECRET")
    
    # 应用配置
    debug: bool = Field(False, description="调试模式")
    log_level: str = Field("INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$", description="日志级别")
    environment: str = Field("development", pattern="^(development|staging|production)$", description="运行环境")
    
    # 文件存储配置
    upload_path: str = Field("./uploads", description="文件上传路径")
    max_file_size: int = Field(10485760, ge=1024, le=104857600, description="最大文件大小(字节)")  # 10MB
    
    # 安全配置
    allowed_origins: list[str] = Field(
        default=["http://localhost:3000"], 
        description="允许的CORS源"
    )
    rate_limit_per_minute: int = Field(100, ge=1, le=1000, description="每分钟请求限制")
    
    @property
    def database_url(self) -> str:
        """获取数据库连接URL"""
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"
            "?charset=utf8mb4"
        )
    
    @property
    def redis_url(self) -> str:
        """获取Redis连接URL"""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/0"
        return f"redis://{self.redis_host}:{self.redis_port}/0"
    
    @property
    def broker_url(self) -> str:
        """获取消息队列连接URL"""
        return (
            f"amqp://{self.rabbitmq_user}:{self.rabbitmq_password}"
            f"@{self.rabbitmq_host}:{self.rabbitmq_port}//"
        )
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "forbid",  # 禁止额外字段
    }


# 全局配置实例
settings = Settings()