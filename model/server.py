# 服务器模型
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, DateTime, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.db import Base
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

# 服务器状态枚举
ServerStatus = Enum('active', 'inactive', 'maintenance', 'decommissioned', name='server_status')

# 服务器分组模型
class ServerGroup(Base):
    """服务器分组模型"""
    __tablename__ = 'server_groups'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='分组ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('GRP'), comment='实例ID')
    name = Column(String(255), nullable=False, unique=True, comment='分组名称')
    description = Column(Text, comment='分组描述')
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='创建人ID')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    servers = relationship('Server', back_populates='group', cascade='all, delete-orphan')
    creator = relationship('User', backref='created_server_groups')

# 服务器模型
class Server(Base):
    """服务器模型"""
    __tablename__ = 'servers'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='服务器ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('SRV'), comment='实例ID')
    hostname = Column(String(255), nullable=False, unique=True, comment='主机名')
    ip_address = Column(String(50), nullable=False, unique=True, comment='IP地址')
    os_type = Column(String(50), nullable=False, comment='操作系统类型')
    os_version = Column(String(50), nullable=False, comment='操作系统版本')
    cpu_model = Column(String(255), nullable=False, comment='CPU型号')
    cpu_cores = Column(Integer, nullable=False, comment='CPU核心数')
    memory = Column(Integer, nullable=False, comment='内存大小（GB）')
    disk_capacity = Column(Integer, nullable=False, comment='磁盘容量（GB）')
    status = Column(ServerStatus, nullable=False, default='active', comment='状态')
    group_id = Column(Integer, ForeignKey('server_groups.id'), comment='所属分组ID')
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='创建人ID')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    group = relationship('ServerGroup', back_populates='servers')
    services = relationship('Service', secondary='service_servers', back_populates='servers')
    creator = relationship('User', backref='created_servers')
    # 暂时移除多态关联，确保数据库初始化成功
    # monitoring_data = relationship('MonitoringData', 
    #                               primaryjoin="Server.id == MonitoringData.resource_id AND MonitoringData.resource_type == 'server'",
    #                               viewonly=True)
