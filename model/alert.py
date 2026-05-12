# 告警模型
from sqlalchemy import Column, Integer, String, Enum, Float, ForeignKey, DateTime, Text, Boolean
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

# 操作符枚举
OperatorEnum = Enum('>', '<', '>=', '<=', '==', '!=', name='operator')

# 告警级别枚举
SeverityEnum = Enum('info', 'warning', 'critical', name='severity')

# 告警状态枚举
AlertStatus = Enum('triggered', 'acknowledged', 'resolved', name='alert_status')

# 告警规则模型
class AlertRule(Base):
    """告警规则模型"""
    __tablename__ = 'alert_rules'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='规则ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('RULE'), comment='实例ID')
    name = Column(String(255), nullable=False, comment='规则名称')
    resource_type = Column(Enum('server', 'network', 'network_device', 'storage', 'storage_device', name='resource_type'), nullable=False, comment='资源类型')
    metric_name = Column(String(255), nullable=False, comment='指标名称')
    operator = Column(OperatorEnum, nullable=False, comment='运算符')
    threshold = Column(Float, nullable=False, comment='阈值')
    severity = Column(SeverityEnum, nullable=False, comment='告警级别')
    enabled = Column(Boolean, nullable=False, default=True, comment='是否启用')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 关系
    alerts = relationship('Alert', back_populates='rule', cascade='all, delete-orphan')

# 告警模型
class Alert(Base):
    """告警模型"""
    __tablename__ = 'alerts'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='告警ID')
    instance_id = Column(String(255), nullable=False, unique=True, default=lambda: generate_instance_id('ALERT'), comment='实例ID')
    rule_id = Column(Integer, ForeignKey('alert_rules.id'), nullable=True, comment='规则ID')
    resource_id = Column(String(255), nullable=False, comment='资源ID')
    resource_type = Column(Enum('server', 'network', 'network_device', 'storage', 'storage_device', name='resource_type'), nullable=False, comment='资源类型')
    metric_value = Column(Float, nullable=False, comment='指标值')
    severity = Column(SeverityEnum, nullable=False, comment='告警级别')
    status = Column(AlertStatus, nullable=False, default='triggered', comment='告警状态')
    message = Column(Text, nullable=False, comment='告警信息')
    created_at = Column(DateTime, nullable=False, default=func.now(), comment='创建时间')
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now(), comment='更新时间')
    acknowledged_at = Column(DateTime, nullable=True, comment='确认时间')
    acknowledged_by = Column(Integer, ForeignKey('users.id'), nullable=True, comment='确认人ID')
    resolved_at = Column(DateTime, nullable=True, comment='解决时间')
    resolved_by = Column(Integer, ForeignKey('users.id'), nullable=True, comment='解决人ID')
    
    # 关系
    acknowledged_user = relationship('User', foreign_keys=[acknowledged_by], backref='acknowledged_alerts')
    resolved_user = relationship('User', foreign_keys=[resolved_by], backref='resolved_alerts')
    
    # 关系
    rule = relationship('AlertRule', back_populates='alerts')
