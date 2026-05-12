# 告警管理控制器
from tornado.web import RequestHandler
from model.alert import AlertRule, Alert
from utils.alert import evaluate_alert_conditions
from utils.db import get_db
from sqlalchemy.sql import func
from utils.audit import log_audit
import json


##  python3 alert_api.py --resource-id SERVER-001 --resource-type server --metric-value 95 --severity critical --message "服务器CPU使用率过高"

# 告警规则控制器类
class AlertRuleController(RequestHandler):
    """告警规则控制器"""
    
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    async def get(self):
        """获取告警规则列表"""
        # 获取查询参数
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 10))
        resource_type = self.get_argument('resource_type', '')
        
        # 构建查询
        query = self.db.query(AlertRule)
        
        # 添加过滤条件
        if resource_type:
            query = query.filter(AlertRule.resource_type == resource_type)
        
        # 计算总数
        total = query.count()
        
        # 分页
        rules = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 构建响应数据
        data = []
        for rule in rules:
            data.append({
                'id': rule.id,
                'name': rule.name,
                'resource_type': rule.resource_type,
                'metric_name': rule.metric_name,
                'operator': rule.operator,
                'threshold': rule.threshold,
                'severity': rule.severity,
                'enabled': rule.enabled,
                'created_at': rule.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': rule.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取告警规则列表成功',
            'data': data,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    
    def write_json(self, data, status_code=200):
        """返回JSON响应"""
        self.set_header('Content-Type', 'application/json')
        self.set_status(status_code)
        self.write(json.dumps(data, ensure_ascii=False))

# 告警控制器类
class AlertController(RequestHandler):
    """告警控制器"""
    
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    async def get(self, alert_id=None):
        """获取告警记录列表或单个告警详情"""
        if alert_id:
            # 获取单个告警详情
            try:
                alert_id = int(alert_id)
                # 构建查询，加载关联的用户信息
                from model.user import User
                from sqlalchemy.orm import aliased
                acknowledged_user = aliased(User)
                resolved_user = aliased(User)
                
                alert = self.db.query(Alert).outerjoin(acknowledged_user, Alert.acknowledged_by == acknowledged_user.id).outerjoin(resolved_user, Alert.resolved_by == resolved_user.id).filter(Alert.id == alert_id).first()
                
                if not alert:
                    self.write_json({
                        'status': 'error',
                        'message': '告警不存在'
                    }, 404)
                    return
                
                # 构建响应数据
                alert_data = {
                    'id': alert.id,
                    'rule_id': alert.rule_id,
                    'resource_id': alert.resource_id,
                    'resource_type': alert.resource_type,
                    'metric_value': alert.metric_value,
                    'severity': alert.severity,
                    'status': alert.status,
                    'message': alert.message,
                    'created_at': alert.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'updated_at': alert.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'acknowledged_at': alert.acknowledged_at.strftime('%Y-%m-%d %H:%M:%S') if alert.acknowledged_at else None,
                    'acknowledged_by': alert.acknowledged_user.username if hasattr(alert, 'acknowledged_user') and alert.acknowledged_user else None,
                    'resolved_at': alert.resolved_at.strftime('%Y-%m-%d %H:%M:%S') if alert.resolved_at else None,
                    'resolved_by': alert.resolved_user.username if hasattr(alert, 'resolved_user') and alert.resolved_user else None
                }
                
                # 返回响应
                self.write_json({
                    'status': 'ok',
                    'message': '获取告警详情成功',
                    'data': alert_data
                })
            except ValueError:
                self.write_json({
                    'status': 'error',
                    'message': '无效的告警ID'
                }, 400)
            except Exception as e:
                self.write_json({
                    'status': 'error',
                    'message': f'获取告警详情失败: {str(e)}'
                }, 500)
        else:
            # 获取告警记录列表
            # 获取查询参数
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            status = self.get_argument('status', '')
            severity = self.get_argument('severity', '')
            resource_type = self.get_argument('resource_type', '')
            search = self.get_argument('search', '')
            
            # 构建查询，加载关联的用户信息
            from model.user import User
            from sqlalchemy.orm import aliased
            acknowledged_user = aliased(User)
            resolved_user = aliased(User)
            query = self.db.query(Alert).outerjoin(acknowledged_user, Alert.acknowledged_by == acknowledged_user.id).outerjoin(resolved_user, Alert.resolved_by == resolved_user.id)
            
            # 添加过滤条件
            if status:
                query = query.filter(Alert.status == status)
            if severity:
                query = query.filter(Alert.severity == severity)
            if resource_type:
                query = query.filter(Alert.resource_type == resource_type)
            if search:
                # 按资源ID、资源类型、告警信息进行搜索
                from sqlalchemy import or_
                search_term = f'%{search}%'
                query = query.filter(
                    or_(
                        Alert.resource_id.like(search_term),
                        Alert.resource_type.like(search_term),
                        Alert.message.like(search_term)
                    )
                )
            
            # 计算总数
            total = query.count()
            
            # 分页
            alerts = query.order_by(Alert.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
            
            # 构建响应数据
            data = []
            for alert in alerts:
                data.append({
                    'id': alert.id,
                    'rule_id': alert.rule_id,
                    'resource_id': alert.resource_id,
                    'resource_type': alert.resource_type,
                    'metric_value': alert.metric_value,
                    'severity': alert.severity,
                    'status': alert.status,
                    'message': alert.message,
                    'created_at': alert.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'updated_at': alert.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'acknowledged_at': alert.acknowledged_at.strftime('%Y-%m-%d %H:%M:%S') if alert.acknowledged_at else None,
                    'acknowledged_by': alert.acknowledged_user.username if hasattr(alert, 'acknowledged_user') and alert.acknowledged_user else None,
                    'resolved_at': alert.resolved_at.strftime('%Y-%m-%d %H:%M:%S') if alert.resolved_at else None,
                    'resolved_by': alert.resolved_user.username if hasattr(alert, 'resolved_user') and alert.resolved_user else None
                })
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '获取告警记录列表成功',
                'data': data,
                'total': total,
                'page': page,
                'page_size': page_size
            })
    
    async def post(self):
        """新增告警信息"""
        try:
            # 从请求头获取并验证JWT令牌
            auth_header = self.request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                self.write_json({
                    'status': 'error',
                    'message': '缺少认证令牌'
                }, 401)
                return
            
            token = auth_header.split('Bearer ')[1]
            from utils.auth import get_current_user
            try:
                current_user = get_current_user(token, self.db)
            except Exception as auth_error:
                # 令牌过期或无效
                self.write_json({
                    'status': 'error',
                    'message': str(auth_error)
                }, 401)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 验证必填字段
            required_fields = ['resource_id', 'resource_type', 'metric_value', 'severity', 'message']
            for field in required_fields:
                if field not in data or not data[field]:
                    self.write_json({
                        'status': 'error',
                        'message': f'缺少必填字段: {field}'
                    }, 400)
                    return
            
            # 创建告警实例
            from model.alert import Alert
            import uuid
            
            alert = Alert(
                instance_id=f'ALT-{uuid.uuid4().hex[:10].upper()}',
                resource_id=data['resource_id'],
                resource_type=data['resource_type'],
                metric_value=data['metric_value'],
                severity=data['severity'],
                status=data.get('status', 'triggered'),
                message=data['message'],
                rule_id=data.get('rule_id')
            )
            
            # 保存到数据库
            self.db.add(alert)
            self.db.commit()
            
            # 记录审计日志
            log_audit(
                self.db,
                current_user,
                'create',
                'alert',
                alert.id,
                f'告警: {alert.message}',
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '告警创建成功',
                'data': {
                    'id': alert.id,
                    'instance_id': alert.instance_id,
                    'resource_id': alert.resource_id,
                    'resource_type': alert.resource_type,
                    'metric_value': alert.metric_value,
                    'severity': alert.severity,
                    'status': alert.status,
                    'message': alert.message,
                    'created_at': alert.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
            }, 201)
            
        except json.JSONDecodeError:
            self.write_json({
                'status': 'error',
                'message': '请求数据格式错误'
            }, 400)
        except Exception as e:
            self.db.rollback()
            import traceback
            print(f"创建告警失败: {str(e)}")
            print(traceback.format_exc())
            self.write_json({
                'status': 'error',
                'message': f'创建告警失败: {str(e)}'
            }, 500)
    
    async def put(self, alert_id):
        """更新告警状态"""
        try:
            # 从请求头获取并验证JWT令牌
            auth_header = self.request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                self.write_json({
                    'status': 'error',
                    'message': '缺少认证令牌'
                }, 401)
                return
            
            token = auth_header.split('Bearer ')[1]
            from utils.auth import get_current_user
            try:
                current_user = get_current_user(token, self.db)
            except Exception as auth_error:
                # 令牌过期或无效
                self.write_json({
                    'status': 'error',
                    'message': str(auth_error)
                }, 401)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            status = data.get('status')
            
            # 获取告警
            alert = self.db.query(Alert).filter(Alert.id == int(alert_id)).first()
            if not alert:
                self.write_json({
                    'status': 'error',
                    'message': '告警不存在'
                }, 404)
                return
            
            # 更新告警状态
            alert.status = status
            
            # 记录确认或解决的时间和操作人
            if status == 'acknowledged':
                alert.acknowledged_at = func.now()
                alert.acknowledged_by = current_user.id
            elif status == 'resolved':
                alert.resolved_at = func.now()
                alert.resolved_by = current_user.id
            
            self.db.commit()
            
            # 记录审计日志
            log_audit(
                self.db,
                current_user,
                'update',
                'alert',
                alert.id,
                f'告警: {alert.message}',
                old_data={'status': alert.status},
                new_data={'status': status},
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '告警状态更新成功'
            })
        except json.JSONDecodeError:
            self.write_json({
                'status': 'error',
                'message': '请求数据格式错误'
            }, 400)
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'更新告警状态失败: {str(e)}'
            }, 500)
    
    def write_json(self, data, status_code=200):
        """返回JSON响应"""
        self.set_header('Content-Type', 'application/json')
        self.set_status(status_code)
        self.write(json.dumps(data, ensure_ascii=False))
