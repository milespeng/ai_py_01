# 中间件管理控制器
from tornado.web import RequestHandler
from model.resource import Middleware
from utils.audit import log_audit
from utils.db import get_db
from sqlalchemy import or_
import json

# 中间件控制器类
class MiddlewareController(RequestHandler):
    """中间件控制器"""
    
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
        """获取中间件列表或单个中间件详情"""
        # 检查是否请求单个中间件详情
        if instance_id:
            await self.get_middleware(instance_id)
            return
            
        # 获取查询参数
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 10))
        search = self.get_argument('search', '')
        type = self.get_argument('type', '')
        status = self.get_argument('status', '')
        
        # 构建查询，加载creator信息
        from model.user import User
        query = self.db.query(Middleware).outerjoin(User, Middleware.creator_id == User.id)
        
        # 添加搜索条件
        if search:
            query = query.filter(
                or_(
                    Middleware.name.like(f'%{search}%'),
                    Middleware.host.like(f'%{search}%')
                )
            )
        
        if type:
            query = query.filter(Middleware.type == type)
        
        if status:
            query = query.filter(Middleware.status == status)
        
        # 计算总数
        total = query.count()
        
        # 分页
        middleware_list = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 构建响应数据
        data = []
        for middleware in middleware_list:
            data.append({
                'id': middleware.id,
                'instance_id': middleware.instance_id,
                'name': middleware.name,
                'type': middleware.type,
                'host': middleware.host,
                'port': middleware.port,
                'status': middleware.status,
                'description': middleware.description,
                'creator': middleware.creator.username if middleware.creator else None,
                'created_at': middleware.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': middleware.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取中间件列表成功',
            'data': data,
            'total': total,
            'page': page,
            'page_size': page_size
        })
        
    async def get_middleware(self, instance_id):
        """获取单个中间件详情"""
        middleware = self.db.query(Middleware).filter(Middleware.instance_id == instance_id).first()
        
        if not middleware:
            self.write_json({
                'status': 'error',
                'message': '中间件不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = {
            'id': middleware.id,
            'instance_id': middleware.instance_id,
            'name': middleware.name,
            'type': middleware.type,
            'host': middleware.host,
            'port': middleware.port,
            'status': middleware.status,
            'description': middleware.description,
            'created_at': middleware.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': middleware.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取中间件详情成功',
            'data': data
        })
        
    async def post(self):
        """新增中间件"""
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
            required_fields = ['name', 'type', 'host', 'port']
            for field in required_fields:
                if field not in data or not data[field]:
                    self.write_json({
                        'status': 'error',
                        'message': f'缺少必填字段: {field}'
                    }, 400)
                    return
            
            # 检查中间件名称是否已存在
            if self.db.query(Middleware).filter(Middleware.name == data['name']).first():
                self.write_json({
                    'status': 'error',
                    'message': '中间件名称已存在'
                }, 400)
                return
            
            # 创建中间件实例
            middleware = Middleware(
                name=data['name'],
                type=data['type'],
                host=data['host'],
                port=data['port'],
                status=data.get('status', 'active'),
                description=data.get('description', ''),
                creator_id=current_user.id
            )
            
            # 保存到数据库
            self.db.add(middleware)
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'create',
                'middleware',
                middleware.id,
                middleware.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '中间件创建成功',
                'data': {
                    'id': middleware.id,
                    'instance_id': middleware.instance_id,
                    'name': middleware.name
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
                'message': f'创建中间件失败: {str(e)}'
            }, 500)
    
    async def put(self, instance_id):
        """更新中间件信息"""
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
            
            # 获取中间件实例
            middleware = self.db.query(Middleware).filter(Middleware.instance_id == instance_id).first()
            
            if not middleware:
                self.write_json({
                    'status': 'error',
                    'message': '中间件不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 更新字段
            if 'name' in data and data['name'] != middleware.name:
                # 检查新名称是否已存在
                if self.db.query(Middleware).filter(Middleware.name == data['name'], Middleware.instance_id != instance_id).first():
                    self.write_json({
                        'status': 'error',
                        'message': '中间件名称已存在'
                    }, 400)
                    return
                middleware.name = data['name']
            
            if 'type' in data:
                middleware.type = data['type']
            
            if 'host' in data:
                middleware.host = data['host']
            
            if 'port' in data:
                middleware.port = data['port']
            
            if 'status' in data:
                middleware.status = data['status']
            
            if 'description' in data:
                middleware.description = data['description']
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'middleware',
                middleware.id,
                middleware.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '中间件更新成功',
                'data': {
                    'id': middleware.id,
                    'instance_id': middleware.instance_id,
                    'name': middleware.name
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
                'message': f'更新中间件失败: {str(e)}'
            }, 500)
    
    async def delete(self, instance_id):
        """删除中间件"""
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
            
            # 获取中间件实例
            middleware = self.db.query(Middleware).filter(Middleware.instance_id == instance_id).first()
            
            if not middleware:
                self.write_json({
                    'status': 'error',
                    'message': '中间件不存在'
                }, 404)
                return
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'delete',
                'middleware',
                middleware.id,
                middleware.name,
                old_data=None,
                new_data={
                    'id': middleware.id,
                    'instance_id': middleware.instance_id,
                    'name': middleware.name
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 删除中间件
            self.db.delete(middleware)
            self.db.commit()
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '中间件删除成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'删除中间件失败: {str(e)}'
            }, 500)
