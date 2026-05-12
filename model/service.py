# 服务模型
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

# 服务状态枚举
ServiceStatus = Enum('active', 'inactive', name='service_status')

# 服务模型
class Service(Base):
    """服务模型"""
    __tablename__ = 'services'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='服务ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('SVC'), comment='实例ID')
    name = Column(String(255), nullable=False, unique=True, comment='服务名称')
    description = Column(Text, comment='服务描述')
    status = Column(ServiceStatus, nullable=False, default='active', comment='状态')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    users = relationship('User', secondary='service_users', back_populates='services')
    servers = relationship('Server', secondary='service_servers', back_populates='services')
    databases = relationship('Database', secondary='service_databases', back_populates='services')
    middleware = relationship('Middleware', secondary='service_middleware', back_populates='services')
    domains = relationship('Domain', secondary='service_domains', back_populates='services')
    storage = relationship('Storage', secondary='service_storage', back_populates='services')

# 服务用户关联表
service_user_table = Table('service_users', Base.metadata,
    Column('service_id', Integer, ForeignKey('services.id'), primary_key=True, comment='服务ID'),
    Column('user_instance_id', String(255), ForeignKey('users.instance_id'), primary_key=True, comment='用户实例ID')
)

# 服务服务器关联表
service_server_table = Table('service_servers', Base.metadata,
    Column('service_id', Integer, ForeignKey('services.id'), primary_key=True, comment='服务ID'),
    Column('server_instance_id', String(255), ForeignKey('servers.instance_id'), primary_key=True, comment='服务器实例ID')
)

# 服务数据库关联表
service_database_table = Table('service_databases', Base.metadata,
    Column('service_id', Integer, ForeignKey('services.id'), primary_key=True, comment='服务ID'),
    Column('database_instance_id', String(255), ForeignKey('databases.instance_id'), primary_key=True, comment='数据库实例ID')
)

# 服务中间件关联表
service_middleware_table = Table('service_middleware', Base.metadata,
    Column('service_id', Integer, ForeignKey('services.id'), primary_key=True, comment='服务ID'),
    Column('middleware_instance_id', String(255), ForeignKey('middleware.instance_id'), primary_key=True, comment='中间件实例ID')
)

# 服务域名关联表
service_domain_table = Table('service_domains', Base.metadata,
    Column('service_id', Integer, ForeignKey('services.id'), primary_key=True, comment='服务ID'),
    Column('domain_instance_id', String(255), ForeignKey('domains.instance_id'), primary_key=True, comment='域名实例ID')
)

# 服务存储关联表
service_storage_table = Table('service_storage', Base.metadata,
    Column('service_id', Integer, ForeignKey('services.id'), primary_key=True, comment='服务ID'),
    Column('storage_instance_id', String(255), ForeignKey('storage.instance_id'), primary_key=True, comment='存储实例ID')
)
