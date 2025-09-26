"""
认证服务
处理用户认证、JWT令牌生成等功能
"""
from datetime import datetime, timedelta
from typing import Optional, Union
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """认证服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """获取密码哈希值"""
        return pwd_context.hash(password)
    
    async def authenticate_user(self, username: str, password: str, ip_address: Optional[str] = None) -> Optional[User]:
        """
        验证用户凭据
        
        Args:
            username: 用户名或邮箱
            password: 密码
            ip_address: 登录IP地址
            
        Returns:
            验证成功返回用户对象，否则返回None
        """
        # 先按用户名查找
        user = self.db.query(User).filter(User.username == username).first()
        
        # 如果用户名未找到，按邮箱查找
        if not user:
            user = self.db.query(User).filter(User.email == username).first()
        
        if not user:
            return None
            
        # 检查账户是否被锁定
        if user.is_account_locked():
            return None
        
        # 验证密码
        if not self.verify_password(password, user.hashed_password):
            # 密码错误，增加失败次数
            user.increment_login_attempts()
            self.db.commit()
            return None
        
        # 登录成功，更新登录信息
        if ip_address:
            user.update_last_login(ip_address)
            self.db.commit()
        
        return user
    
    def validate_password_strength(self, password: str) -> tuple[bool, str]:
        """
        验证密码强度
        
        Args:
            password: 密码
            
        Returns:
            (is_valid, error_message)
        """
        if len(password) < 8:
            return False, "密码长度至少8位"
        
        if len(password) > 128:
            return False, "密码长度不能超过128位"
            
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
        
        if not (has_upper and has_lower and has_digit):
            return False, "密码必须包含大小写字母和数字"
            
        return True, ""
    
    def create_access_token(
        self,
        data: dict,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        创建JWT访问令牌
        
        Args:
            data: 要编码的数据
            expires_delta: 过期时间差
            
        Returns:
            JWT令牌字符串
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.jwt_access_token_expire_minutes
            )
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm
        )
        
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """
        验证JWT令牌
        
        Args:
            token: JWT令牌
            
        Returns:
            令牌有效返回载荷，否则返回None
        """
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[settings.jwt_algorithm]
            )
            return payload
        except JWTError:
            return None
    
    def get_user_from_token(self, token: str) -> Optional[User]:
        """
        从令牌获取用户
        
        Args:
            token: JWT令牌
            
        Returns:
            用户对象或None
        """
        payload = self.verify_token(token)
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        try:
            user = self.db.query(User).filter(User.id == int(user_id)).first()
            return user
        except (ValueError, TypeError):
            return None