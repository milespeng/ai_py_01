# 监控数据模型
from sqlalchemy import Column, Integer, String, Enum, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from utils.db import Base

# 资源类型枚举
ResourceType = Enum('server', 'network', 'storage', name='resource_type')

# 监控数据模型
class MonitoringData(Base):
    """监控数据模型"""
    __tablename__ = 'monitoring_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='数据ID')
    resource_id = Column(Integer, nullable=False, comment='资源ID')
    resource_type = Column(ResourceType, nullable=False, comment='资源类型')
    metric_name = Column(String(255), nullable=False, comment='指标名称')
    metric_value = Column(Float, nullable=False, comment='指标值')
    collected_at = Column(DateTime, nullable=False, default=func.now(), comment='采集时间')
    
    # 暂时移除多态关联，确保数据库初始化成功
    # server = relationship('Server', 
    #                      primaryjoin="MonitoringData.resource_id == Server.id AND MonitoringData.resource_type == 'server'",
    #                      viewonly=True)
