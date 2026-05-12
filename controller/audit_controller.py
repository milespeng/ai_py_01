# 审计日志控制器
from tornado.web import RequestHandler
from sqlalchemy import and_, or_, func
from model.audit import AuditLog
from utils.db import get_db
from utils.auth import require_permission
import json
from datetime import datetime
import csv
import io

class AuditLogController(RequestHandler):
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    @require_permission('view_audit')
    async def get(self):
        """获取审计日志列表，支持分页和多条件过滤"""
        try:
            # 获取分页参数
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            offset = (page - 1) * page_size
            
            # 构建查询条件
            filters = []
            
            # 操作人
            user = self.get_argument('user', None)
            if user:
                filters.append(AuditLog.username.like(f'%{user}%'))
            
            # 操作类型
            action_type = self.get_argument('action_type', None)
            if action_type:
                filters.append(AuditLog.action_type == action_type)
            
            # 资源类型
            resource_type = self.get_argument('resource_type', None)
            if resource_type:
                filters.append(AuditLog.resource_type.like(f'%{resource_type}%'))
            
            # 开始时间
            start_time = self.get_argument('start_time', None)
            if start_time:
                start_datetime = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                filters.append(AuditLog.action_time >= start_datetime)
            
            # 结束时间
            end_time = self.get_argument('end_time', None)
            if end_time:
                end_datetime = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
                filters.append(AuditLog.action_time <= end_datetime)
            
            # 操作IP
            ip = self.get_argument('ip', None)
            if ip:
                filters.append(AuditLog.ip_address.like(f'%{ip}%'))
            
            # 构建查询
            query = self.db.query(AuditLog)
            if filters:
                query = query.filter(and_(*filters))
            
            # 获取总数
            total = query.count()
            
            # 排序并分页
            logs = query.order_by(AuditLog.action_time.desc()).offset(offset).limit(page_size).all()
            
            # 格式化结果
            items = []
            for log in logs:
                items.append({
                    'id': log.id,
                    'user_id': log.user_id,
                    'username': log.username,
                    'action_type': log.action_type,
                    'resource_type': log.resource_type,
                    'resource_id': log.resource_id,
                    'resource_name': log.resource_name,
                    'old_data': log.old_data,
                    'new_data': log.new_data,
                    'ip_address': log.ip_address,
                    'user_agent': log.user_agent,
                    'action_time': log.action_time.isoformat(),
                    'description': log.description
                })
            
            self.write({
                'success': True,
                'data': {
                    'items': items,
                    'total': total,
                    'page': page,
                    'page_size': page_size
                }
            })
        except Exception as e:
            self.write({
                'success': False,
                'message': f'获取审计日志失败: {str(e)}'
            })

class AuditLogDetailController(RequestHandler):
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    @require_permission('view_audit')
    async def get(self, log_id):
        """获取审计日志详情"""
        try:
            log = self.db.query(AuditLog).filter_by(id=log_id).first()
            if not log:
                self.write({
                    'success': False,
                    'message': '审计日志不存在'
                })
                return
            
            # 格式化结果
            data = {
                'id': log.id,
                'user_id': log.user_id,
                'username': log.username,
                'action_type': log.action_type,
                'resource_type': log.resource_type,
                'resource_id': log.resource_id,
                'resource_name': log.resource_name,
                'old_data': log.old_data,
                'new_data': log.new_data,
                'ip_address': log.ip_address,
                'user_agent': log.user_agent,
                'action_time': log.action_time.isoformat(),
                'description': log.description
            }
            
            self.write({
                'success': True,
                'data': data
            })
        except Exception as e:
            self.write({
                'success': False,
                'message': f'获取审计日志详情失败: {str(e)}'
            })

class AuditLogExportController(RequestHandler):
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    @require_permission('export_audit')
    async def get(self):
        """导出审计日志，支持多条件过滤"""
        try:
            # 构建查询条件
            filters = []
            
            # 操作人
            user = self.get_argument('user', None)
            if user:
                filters.append(AuditLog.username.like(f'%{user}%'))
            
            # 操作类型
            action_type = self.get_argument('action_type', None)
            if action_type:
                filters.append(AuditLog.action_type == action_type)
            
            # 资源类型
            resource_type = self.get_argument('resource_type', None)
            if resource_type:
                filters.append(AuditLog.resource_type.like(f'%{resource_type}%'))
            
            # 开始时间
            start_time = self.get_argument('start_time', None)
            if start_time:
                start_datetime = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                filters.append(AuditLog.action_time >= start_datetime)
            
            # 结束时间
            end_time = self.get_argument('end_time', None)
            if end_time:
                end_datetime = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
                filters.append(AuditLog.action_time <= end_datetime)
            
            # 操作IP
            ip = self.get_argument('ip', None)
            if ip:
                filters.append(AuditLog.ip_address.like(f'%{ip}%'))
            
            # 构建查询
            query = self.db.query(AuditLog)
            if filters:
                query = query.filter(and_(*filters))
            
            # 获取所有日志
            logs = query.order_by(AuditLog.action_time.desc()).all()
            
            # 创建CSV文件
            output = io.StringIO()
            writer = csv.writer(output)
            
            # 写入表头
            writer.writerow(['操作时间', '操作人', '操作类型', '资源类型', '资源ID', '资源名称', '操作IP', '客户端信息', '操作描述', '变更前数据', '变更后数据'])
            
            # 写入数据
            for log in logs:
                writer.writerow([
                    log.action_time.isoformat(),
                    log.username,
                    log.action_type,
                    log.resource_type,
                    log.resource_id,
                    log.resource_name or '',
                    log.ip_address,
                    log.user_agent or '',
                    log.description or '',
                    json.dumps(log.old_data) if log.old_data else '',
                    json.dumps(log.new_data) if log.new_data else ''
                ])
            
            # 设置响应头
            self.set_header('Content-Type', 'text/csv')
            self.set_header('Content-Disposition', f'attachment; filename="audit_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"')
            
            # 写入响应
            self.write(output.getvalue())
        except Exception as e:
            # 设置JSON响应头
            self.set_header('Content-Type', 'application/json')
            self.write({
                'success': False,
                'message': f'导出审计日志失败: {str(e)}'
            })

class AuditLogStatsController(RequestHandler):
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    @require_permission('view_audit')
    async def get(self):
        """获取审计日志统计分析"""
        try:
            # 操作类型统计
            action_type_stats = {}
            action_type_result = self.db.query(AuditLog.action_type, func.count(AuditLog.id)).group_by(AuditLog.action_type).all()
            for action_type, count in action_type_result:
                action_type_stats[action_type] = count
            
            # 资源类型统计
            resource_type_stats = {}
            resource_type_result = self.db.query(AuditLog.resource_type, func.count(AuditLog.id)).group_by(AuditLog.resource_type).all()
            for resource_type, count in resource_type_result:
                resource_type_stats[resource_type] = count
            
            # 最近7天操作趋势
            recent_trend = []
            for i in range(6, -1, -1):
                date = datetime.now().date() - datetime.timedelta(days=i)
                start_datetime = datetime.combine(date, datetime.min.time())
                end_datetime = datetime.combine(date, datetime.max.time())
                
                count = self.db.query(func.count(AuditLog.id)).filter(
                    and_(
                        AuditLog.action_time >= start_datetime,
                        AuditLog.action_time <= end_datetime
                    )
                ).scalar()
                
                recent_trend.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'count': count
                })
            
            # 构建统计结果
            stats = {
                'action_type_stats': action_type_stats,
                'resource_type_stats': resource_type_stats,
                'recent_trend': recent_trend
            }
            
            self.write({
                'success': True,
                'data': stats
            })
        except Exception as e:
            self.write({
                'success': False,
                'message': f'获取审计日志统计失败: {str(e)}'
            })
