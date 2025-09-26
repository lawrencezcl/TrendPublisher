"""
用户相关数据模型
"""
from sqlalchemy import Column, String, Boolean, Text, DateTime, Integer
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.base import BaseModel


class User(BaseModel):
    """用户模型"""
    
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    avatar_url = Column(String(500))
    bio = Column(Text)
    
    # 安全增强字段
    login_attempts = Column(Integer, default=0, nullable=False, comment="登录失败次数")
    locked_until = Column(DateTime, nullable=True, comment="账户锁定到期时间")
    last_login_at = Column(DateTime, nullable=True, comment="最后登录时间")
    last_login_ip = Column(String(45), nullable=True, comment="最后登录IP")
    password_changed_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="密码修改时间")
    
    def is_account_locked(self) -> bool:
        """检查账户是否被锁定"""
        if self.locked_until is None:
            return False
        return datetime.utcnow() < self.locked_until
    
    def reset_login_attempts(self) -> None:
        """重置登录失败次数"""
        self.login_attempts = 0
        self.locked_until = None
    
    def increment_login_attempts(self) -> None:
        """增加登录失败次数"""
        self.login_attempts += 1
        # 5次失败后锁定30分钟
        if self.login_attempts >= 5:
            from datetime import timedelta
            self.locked_until = datetime.utcnow() + timedelta(minutes=30)
    
    def update_last_login(self, ip_address: str) -> None:
        """更新最后登录信息"""
        self.last_login_at = datetime.utcnow()
        self.last_login_ip = ip_address
        self.reset_login_attempts()
    
    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"