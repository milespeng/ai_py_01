# 域名管理控制器
from tornado.web import RequestHandler
from model.resource import Domain
from utils.audit import log_audit
from utils.db import get_db
from sqlalchemy import or_
import json

# 域名控制器类
class DomainController(RequestHandler):
    """域名控制器"""
    
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    def write_json(self, data: dict, status_code: int = 200):
        """返回JSON响应"""
        self.set_header("Content-Type", "application/json")
        self.set_status(status_code)
        self.write(data)
    
    async def get(self, instance_id=None):
        """获取域名列表或单个域名详情"""
        # 检查是否请求单个域名详情
        if instance_id:
            await self.get_domain(instance_id)
            return
            
        # 获取查询参数
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 10))
        search = self.get_argument('search', '')
        status = self.get_argument('status', '')
        
        # 构建查询，加载creator信息
        from model.user import User
        query = self.db.query(Domain).outerjoin(User, Domain.creator_id == User.id)
        
        # 添加搜索条件
        if search:
            query = query.filter(Domain.name.like(f'%{search}%'))
        
        if status:
            query = query.filter(Domain.status == status)
        
        # 计算总数
        total = query.count()
        
        # 分页
        domains = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 构建响应数据
        data = []
        for domain in domains:
            data.append({
                'id': domain.id,
                'instance_id': domain.instance_id,
                'name': domain.name,
                'status': domain.status,
                'description': domain.description,
                'creator': domain.creator.username if domain.creator else None,
                'created_at': domain.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': domain.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取域名列表成功',
            'data': data,
            'total': total,
            'page': page,
            'page_size': page_size
        })
        
    async def get_domain(self, instance_id):
        """获取单个域名详情"""
        domain = self.db.query(Domain).filter(Domain.instance_id == instance_id).first()
        
        if not domain:
            self.write_json({
                'status': 'error',
                'message': '域名不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = {
            'id': domain.id,
            'instance_id': domain.instance_id,
            'name': domain.name,
            'status': domain.status,
            'description': domain.description,
            'creator': domain.creator.username if domain.creator else None,
            'created_at': domain.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': domain.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取域名详情成功',
            'data': data
        })
        
    async def post(self):
        """新增域名"""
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
            required_fields = ['name']
            for field in required_fields:
                if field not in data or not data[field]:
                    self.write_json({
                        'status': 'error',
                        'message': f'缺少必填字段: {field}'
                    }, 400)
                    return
            
            # 检查域名名称是否已存在
            if self.db.query(Domain).filter(Domain.name == data['name']).first():
                self.write_json({
                    'status': 'error',
                    'message': '域名已存在'
                }, 400)
                return
            
            # 创建域名实例
            domain = Domain(
                name=data['name'],
                status=data.get('status', 'active'),
                description=data.get('description', ''),
                creator_id=current_user.id
            )
            
            # 保存到数据库
            self.db.add(domain)
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'create',
                'domain',
                domain.id,
                domain.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '域名创建成功',
                'data': {
                    'id': domain.id,
                    'instance_id': domain.instance_id,
                    'name': domain.name
                }
            }, 201)
            
        except json.JSONDecodeError:
            self.write_json({
                'status': 'error',
                'message': '请求数据格式错误'
            }, 400)
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'创建域名失败: {str(e)}'
            }, 500)
    
    async def put(self, instance_id):
        """更新域名信息"""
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
            
            # 获取域名实例
            domain = self.db.query(Domain).filter(Domain.instance_id == instance_id).first()
            
            if not domain:
                self.write_json({
                    'status': 'error',
                    'message': '域名不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 更新字段
            if 'name' in data and data['name'] != domain.name:
                # 检查新名称是否已存在
                if self.db.query(Domain).filter(Domain.name == data['name'], Domain.instance_id != instance_id).first():
                    self.write_json({
                        'status': 'error',
                        'message': '域名已存在'
                    }, 400)
                    return
                domain.name = data['name']
            
            if 'status' in data:
                domain.status = data['status']
            
            if 'description' in data:
                domain.description = data['description']
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'domain',
                domain.id,
                domain.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '域名更新成功',
                'data': {
                    'id': domain.id,
                    'instance_id': domain.instance_id,
                    'name': domain.name
                }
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
                'message': f'更新域名失败: {str(e)}'
            }, 500)
    
    async def delete(self, instance_id):
        """删除域名"""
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
            
            # 获取域名实例
            domain = self.db.query(Domain).filter(Domain.instance_id == instance_id).first()
            
            if not domain:
                self.write_json({
                    'status': 'error',
                    'message': '域名不存在'
                }, 404)
                return
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'delete',
                'domain',
                domain.id,
                domain.name,
                old_data=None,
                new_data={
                    'id': domain.id,
                    'instance_id': domain.instance_id,
                    'name': domain.name
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 删除域名
            self.db.delete(domain)
            self.db.commit()
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '域名删除成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'删除域名失败: {str(e)}'
            }, 500)
