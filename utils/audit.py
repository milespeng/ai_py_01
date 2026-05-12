# 审计日志工具函数
from sqlalchemy.orm import Session
from model.audit import AuditLog
from datetime import datetime
import json

class AuditLogger:
    """审计日志记录器"""
    
    @staticmethod
    def log(session: Session, user_id: int, username: str, action_type: str, 
            resource_type: str, resource_id: int, resource_name: str = None, 
            old_data: dict = None, new_data: dict = None, ip_address: str = None, 
            user_agent: str = None, description: str = None):
        """
        记录审计日志
        
        Args:
            session: 数据库会话
            user_id: 操作人ID
            username: 操作人用户名
            action_type: 操作类型（create, update, delete, read, login, logout）
            resource_type: 资源类型
            resource_id: 资源ID
            resource_name: 资源名称
            old_data: 变更前数据
            new_data: 变更后数据
            ip_address: 操作IP地址
            user_agent: 客户端信息
            description: 操作描述
        """
        try:
            # 创建审计日志记录
            audit_log = AuditLog(
                user_id=user_id,
                username=username,
                action_type=action_type,
                resource_type=resource_type,
                resource_id=resource_id,
                resource_name=resource_name,
                old_data=old_data,
                new_data=new_data,
                ip_address=ip_address,
                user_agent=user_agent,
                action_time=datetime.now(),
                description=description
            )
            
            # 添加到会话
            session.add(audit_log)
            session.commit()
            
            return True
        except Exception as e:
            print(f"记录审计日志失败: {str(e)}")
            session.rollback()
            return False
    
    @staticmethod
    def log_login(session: Session, user_id: int, username: str, ip_address: str, 
                 user_agent: str, success: bool):
        """
        记录登录日志
        
        Args:
            session: 数据库会话
            user_id: 用户ID
            username: 用户名
            ip_address: 登录IP地址
            user_agent: 客户端信息
            success: 是否登录成功
        """
        description = f"用户{username}登录{'成功' if success else '失败'}"
        return AuditLogger.log(
            session=session,
            user_id=user_id,
            username=username,
            action_type='login',
            resource_type='user',
            resource_id=user_id,
            resource_name=username,
            ip_address=ip_address,
            user_agent=user_agent,
            description=description
        )
    
    @staticmethod
    def log_logout(session: Session, user_id: int, username: str, ip_address: str, 
                  user_agent: str):
        """
        记录登出日志
        
        Args:
            session: 数据库会话
            user_id: 用户ID
            username: 用户名
            ip_address: 登出IP地址
            user_agent: 客户端信息
        """
        description = f"用户{username}登出"
        return AuditLogger.log(
            session=session,
            user_id=user_id,
            username=username,
            action_type='logout',
            resource_type='user',
            resource_id=user_id,
            resource_name=username,
            ip_address=ip_address,
            user_agent=user_agent,
            description=description
        )
    
    @staticmethod
    def log_create(session: Session, user_id: int, username: str, resource_type: str, 
                  resource_id: int, resource_name: str, data: dict, ip_address: str = None, 
                  user_agent: str = None):
        """
        记录创建操作日志
        
        Args:
            session: 数据库会话
            user_id: 操作人ID
            username: 操作人用户名
            resource_type: 资源类型
            resource_id: 资源ID
            resource_name: 资源名称
            data: 创建的数据
            ip_address: 操作IP地址
            user_agent: 客户端信息
        """
        description = f"创建{resource_type}资源: {resource_name}"
        return AuditLogger.log(
            session=session,
            user_id=user_id,
            username=username,
            action_type='create',
            resource_type=resource_type,
            resource_id=resource_id,
            resource_name=resource_name,
            new_data=data,
            ip_address=ip_address,
            user_agent=user_agent,
            description=description
        )
    
    @staticmethod
    def log_update(session: Session, user_id: int, username: str, resource_type: str, 
                  resource_id: int, resource_name: str, old_data: dict, new_data: dict, 
                  ip_address: str = None, user_agent: str = None):
        """
        记录更新操作日志
        
        Args:
            session: 数据库会话
            user_id: 操作人ID
            username: 操作人用户名
            resource_type: 资源类型
            resource_id: 资源ID
            resource_name: 资源名称
            old_data: 变更前数据
            new_data: 变更后数据
            ip_address: 操作IP地址
            user_agent: 客户端信息
        """
        description = f"更新{resource_type}资源: {resource_name}"
        return AuditLogger.log(
            session=session,
            user_id=user_id,
            username=username,
            action_type='update',
            resource_type=resource_type,
            resource_id=resource_id,
            resource_name=resource_name,
            old_data=old_data,
            new_data=new_data,
            ip_address=ip_address,
            user_agent=user_agent,
            description=description
        )
    
    @staticmethod
    def log_delete(session: Session, user_id: int, username: str, resource_type: str, 
                  resource_id: int, resource_name: str, old_data: dict = None, 
                  ip_address: str = None, user_agent: str = None):
        """
        记录删除操作日志
        
        Args:
            session: 数据库会话
            user_id: 操作人ID
            username: 操作人用户名
            resource_type: 资源类型
            resource_id: 资源ID
            resource_name: 资源名称
            old_data: 删除前数据
            ip_address: 操作IP地址
            user_agent: 客户端信息
        """
        description = f"删除{resource_type}资源: {resource_name}"
        return AuditLogger.log(
            session=session,
            user_id=user_id,
            username=username,
            action_type='delete',
            resource_type=resource_type,
            resource_id=resource_id,
            resource_name=resource_name,
            old_data=old_data,
            ip_address=ip_address,
            user_agent=user_agent,
            description=description
        )
    
    @staticmethod
    def log_read(session: Session, user_id: int, username: str, resource_type: str, 
                 resource_id: int, resource_name: str, ip_address: str = None, 
                 user_agent: str = None):
        """
        记录读取操作日志
        
        Args:
            session: 数据库会话
            user_id: 操作人ID
            username: 操作人用户名
            resource_type: 资源类型
            resource_id: 资源ID
            resource_name: 资源名称
            ip_address: 操作IP地址
            user_agent: 客户端信息
        """
        description = f"查看{resource_type}资源: {resource_name}"
        return AuditLogger.log(
            session=session,
            user_id=user_id,
            username=username,
            action_type='read',
            resource_type=resource_type,
            resource_id=resource_id,
            resource_name=resource_name,
            ip_address=ip_address,
            user_agent=user_agent,
            description=description
        )

# 兼容旧版本的log_audit函数
def log_audit(session: Session, user_obj, action_type: str, 
              resource_type: str, resource_id: int, resource_name: str = None, 
              old_data: dict = None, new_data: dict = None, ip_address: str = None, 
              user_agent: str = None, description: str = None):
    """
    兼容旧版本的审计日志记录函数
    
    Args:
        session: 数据库会话
        user_obj: 用户对象
        action_type: 操作类型
        resource_type: 资源类型
        resource_id: 资源ID
        resource_name: 资源名称
        old_data: 变更前数据
        new_data: 变更后数据
        ip_address: 操作IP地址
        user_agent: 客户端信息
        description: 操作描述
    """
    return AuditLogger.log(
        session=session,
        user_id=user_obj.id,
        username=user_obj.username,
        action_type=action_type,
        resource_type=resource_type,
        resource_id=resource_id,
        resource_name=resource_name,
        old_data=old_data,
        new_data=new_data,
        ip_address=ip_address,
        user_agent=user_agent,
        description=description
    )
