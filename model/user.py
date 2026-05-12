# 用户和权限模型
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.db import Base
import bcrypt
import uuid
import random
import string

# 生成唯一实例ID的函数
def generate_instance_id(prefix="", length=10):
    """生成唯一实例ID"""
    # 生成随机字符串部分
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
    if prefix:
        return f"{prefix}-{random_part}"
    return random_part

# 用户状态枚举
UserStatus = Enum('active', 'inactive', name='user_status')

# 用户模型
class User(Base):
    """用户模型"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='用户ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('USR'), comment='实例ID')
    username = Column(String(50), nullable=False, unique=True, comment='用户名')
    password = Column(String(255), nullable=False, comment='密码（使用bcrypt算法加密存储，不可逆）')
    email = Column(String(255), nullable=False, unique=True, comment='邮箱')
    name = Column(String(255), nullable=False, comment='真实姓名')
    role_id = Column(Integer, ForeignKey('roles.id'), nullable=False, comment='角色ID')
    status = Column(UserStatus, nullable=False, default='active', comment='状态')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    role = relationship('Role', back_populates='users')
    audit_logs = relationship('AuditLog', back_populates='user')
    services = relationship('Service', secondary='service_users', back_populates='users')
    
    # 密码相关方法
    def verify_password(self, password: str) -> bool:
        """验证密码"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password.encode('utf-8'))
    
    @classmethod
    def hash_password(cls, password: str) -> str:
        """生成密码哈希 - 确保密码不超过72字节（bcrypt限制）"""
        # 截断密码至72字节
        password = password[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

# 角色模型
class Role(Base):
    """角色模型"""
    __tablename__ = 'roles'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='角色ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('ROL'), comment='实例ID')
    name = Column(String(50), nullable=False, unique=True, comment='角色名称')
    description = Column(Text, comment='角色描述')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    users = relationship('User', back_populates='role', cascade='all, delete-orphan')
    permissions = relationship('Permission', secondary='role_permissions', back_populates='roles')

# 权限模型
class Permission(Base):
    """权限模型"""
    __tablename__ = 'permissions'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='权限ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('PERM'), comment='实例ID')
    name = Column(String(50), nullable=False, unique=True, comment='权限名称')
    description = Column(Text, comment='权限描述')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    roles = relationship('Role', secondary='role_permissions', back_populates='permissions')

# 角色权限关联模型
class RolePermission(Base):
    """角色权限关联模型"""
    __tablename__ = 'role_permissions'
    
    role_id = Column(Integer, ForeignKey('roles.id'), primary_key=True, comment='角色ID')
    permission_id = Column(Integer, ForeignKey('permissions.id'), primary_key=True, comment='权限ID')
