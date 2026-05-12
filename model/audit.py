# 审计日志模型
from sqlalchemy import Column, BIGINT, Integer, String, Enum, ForeignKey, DateTime, Text, JSON, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.db import Base

# 操作类型枚举
ActionType = Enum('create', 'update', 'delete', 'read', 'login', 'logout', name='action_type')

# 审计日志模型
class AuditLog(Base):
    """审计日志模型"""
    __tablename__ = 'audit_logs'
    
    id = Column(BIGINT, primary_key=True, autoincrement=True, comment='日志ID')
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='操作人ID')
    username = Column(String(50), nullable=False, comment='操作人用户名')
    action_type = Column(ActionType, nullable=False, comment='操作类型')
    resource_type = Column(String(50), nullable=False, comment='资源类型（server, network_device, storage_device等）')
    resource_id = Column(Integer, nullable=False, comment='资源ID')
    resource_name = Column(String(255), comment='资源名称')
    old_data = Column(JSON, comment='变更前数据')
    new_data = Column(JSON, comment='变更后数据')
    ip_address = Column(String(50), nullable=False, comment='操作IP地址')
    user_agent = Column(Text, comment='客户端信息')
    action_time = Column(DateTime, nullable=False, default=func.now(), comment='操作时间')
    description = Column(Text, comment='操作描述')
    
    # 索引
    __table_args__ = (
        Index('idx_audit_user_time', 'user_id', 'action_time'),
        Index('idx_audit_resource', 'resource_type', 'resource_id'),
        Index('idx_audit_action_time', 'action_type', 'action_time'),
        {'comment': '审计日志表，所有操作不可删除', 'mysql_engine': 'InnoDB', 'mysql_row_format': 'COMPRESSED'}
    )
    
    # 关系
    user = relationship('User', back_populates='audit_logs')
