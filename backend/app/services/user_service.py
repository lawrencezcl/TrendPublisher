"""
用户服务
处理用户相关的业务逻辑
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.services.auth_service import AuthService


class UserService:
    """用户服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.auth_service = AuthService(db)
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    async def get_user_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return self.db.query(User).filter(User.username == username).first()
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return self.db.query(User).filter(User.email == email).first()
    
    async def get_users(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None,
        is_superuser: Optional[bool] = None,
        search: Optional[str] = None
    ) -> List[User]:
        """
        获取用户列表
        
        Args:
            skip: 跳过的记录数
            limit: 限制返回的记录数
            is_active: 是否激活状态过滤
            is_superuser: 是否超级用户过滤
            search: 搜索关键词（用户名或邮箱）
        """
        query = self.db.query(User)
        
        # 状态过滤
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        if is_superuser is not None:
            query = query.filter(User.is_superuser == is_superuser)
        
        # 搜索过滤
        if search:
            search_filter = or_(
                User.username.contains(search),
                User.email.contains(search),
                User.full_name.contains(search) if search else False
            )
            query = query.filter(search_filter)
        
        return query.offset(skip).limit(limit).all()
    
    async def create_user(self, user_create: UserCreate) -> User:
        """
        创建新用户
        
        Args:
            user_create: 用户创建数据
            
        Returns:
            创建的用户对象
        """
        # 创建用户对象
        hashed_password = self.auth_service.get_password_hash(user_create.password)
        
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            hashed_password=hashed_password,
            full_name=user_create.full_name,
            is_active=user_create.is_active,
            bio=user_create.bio,
        )
        
        # 保存到数据库
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    async def update_user(
        self,
        user_id: int,
        user_update: UserUpdate
    ) -> Optional[User]:
        """
        更新用户信息
        
        Args:
            user_id: 用户ID
            user_update: 更新数据
            
        Returns:
            更新后的用户对象
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        # 更新字段
        update_data = user_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    async def change_password(
        self,
        user_id: int,
        old_password: str,
        new_password: str
    ) -> bool:
        """
        修改用户密码
        
        Args:
            user_id: 用户ID
            old_password: 旧密码
            new_password: 新密码
            
        Returns:
            成功返回True，失败返回False
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False
        
        # 验证旧密码
        if not self.auth_service.verify_password(old_password, user.hashed_password):
            return False
        
        # 设置新密码
        user.hashed_password = self.auth_service.get_password_hash(new_password)
        self.db.commit()
        
        return True
    
    async def activate_user(self, user_id: int) -> bool:
        """激活用户"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return False
        
        user.is_active = True
        self.db.commit()
        return True
    
    async def deactivate_user(self, user_id: int) -> bool:
        """停用用户"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        self.db.commit()
        return True
    
    async def delete_user(self, user_id: int) -> bool:
        """
        删除用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            成功返回True，失败返回False
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False
        
        self.db.delete(user)
        self.db.commit()
        return True
    
    async def count_users(
        self,
        is_active: Optional[bool] = None,
        is_superuser: Optional[bool] = None
    ) -> int:
        """
        统计用户数量
        
        Args:
            is_active: 是否激活状态过滤
            is_superuser: 是否超级用户过滤
        """
        query = self.db.query(User)
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        if is_superuser is not None:
            query = query.filter(User.is_superuser == is_superuser)
        
        return query.count()