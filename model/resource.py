# 资源模型
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, DateTime, Text, Table
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.db import Base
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

# 数据库类型枚举
DatabaseType = Enum('mysql', 'adb', 'oracle', 'postgresql', 'mongodb', 'redis', name='database_type')

# 数据库状态枚举
DatabaseStatus = Enum('active', 'inactive', name='database_status')

# 数据库模型
class Database(Base):
    """数据库模型"""
    __tablename__ = 'databases'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='数据库ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('DB'), comment='实例ID')
    name = Column(String(255), nullable=False, unique=True, comment='数据库名称')
    type = Column(DatabaseType, nullable=False, comment='数据库类型')
    host = Column(String(255), nullable=False, comment='主机地址')
    port = Column(Integer, nullable=False, comment='端口号')
    status = Column(DatabaseStatus, nullable=False, default='active', comment='状态')
    description = Column(Text, comment='数据库描述')
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='创建人ID')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    services = relationship('Service', secondary='service_databases', back_populates='databases')
    creator = relationship('User', backref='created_databases')

# 中间件类型枚举
MiddlewareType = Enum('redis', 'mq', 'nginx', 'tomcat', 'apache', name='middleware_type')

# 中间件状态枚举
MiddlewareStatus = Enum('active', 'inactive', name='middleware_status')

# 中间件模型
class Middleware(Base):
    """中间件模型"""
    __tablename__ = 'middleware'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='中间件ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('MID'), comment='实例ID')
    name = Column(String(255), nullable=False, unique=True, comment='中间件名称')
    type = Column(MiddlewareType, nullable=False, comment='中间件类型')
    host = Column(String(255), nullable=False, comment='主机地址')
    port = Column(Integer, nullable=False, comment='端口号')
    status = Column(MiddlewareStatus, nullable=False, default='active', comment='状态')
    description = Column(Text, comment='中间件描述')
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='创建人ID')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    services = relationship('Service', secondary='service_middleware', back_populates='middleware')
    creator = relationship('User', backref='created_middleware')

# 域名状态枚举
DomainStatus = Enum('active', 'inactive', name='domain_status')

# 域名模型
class Domain(Base):
    """域名模型"""
    __tablename__ = 'domains'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='域名ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('DOM'), comment='实例ID')
    name = Column(String(255), nullable=False, unique=True, comment='域名名称')
    status = Column(DomainStatus, nullable=False, default='active', comment='状态')
    description = Column(Text, comment='域名描述')
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='创建人ID')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    services = relationship('Service', secondary='service_domains', back_populates='domains')
    creator = relationship('User', backref='created_domains')

# 存储类型枚举
StorageType = Enum('local', 'nfs', 's3', 'ceph', 'nas', 'object', 'block', name='storage_type')

# 存储状态枚举
StorageStatus = Enum('active', 'inactive', name='storage_status')

# 存储模型
class Storage(Base):
    """存储模型"""
    __tablename__ = 'storage'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='存储ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('STR'), comment='实例ID')
    name = Column(String(255), nullable=False, unique=True, comment='存储名称')
    type = Column(StorageType, nullable=False, comment='存储类型')
    path = Column(String(255), nullable=False, comment='存储路径')
    capacity = Column(Integer, nullable=False, comment='存储容量（GB）')
    status = Column(StorageStatus, nullable=False, default='active', comment='状态')
    description = Column(Text, comment='存储描述')
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='创建人ID')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    services = relationship('Service', secondary='service_storage', back_populates='storage')
    creator = relationship('User', backref='created_storage')
