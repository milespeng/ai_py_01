# 数据库管理控制器
from tornado.web import RequestHandler
from model.resource import Database
from utils.audit import log_audit
from utils.db import get_db
from sqlalchemy import or_
import json

# 数据库控制器类
class DatabaseController(RequestHandler):
    """数据库控制器"""
    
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
        """获取数据库列表或单个数据库详情"""
        # 检查是否请求单个数据库详情
        if instance_id:
            await self.get_database(instance_id)
            return
            
        # 获取查询参数
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 10))
        search = self.get_argument('search', '')
        type = self.get_argument('type', '')
        status = self.get_argument('status', '')
        
        # 构建查询，加载creator信息
        from model.user import User
        query = self.db.query(Database).outerjoin(User, Database.creator_id == User.id)
        
        # 添加搜索条件
        if search:
            query = query.filter(
                or_(
                    Database.name.like(f'%{search}%'),
                    Database.host.like(f'%{search}%')
                )
            )
        
        if type:
            query = query.filter(Database.type == type)
        
        if status:
            query = query.filter(Database.status == status)
        
        # 计算总数
        total = query.count()
        
        # 分页
        databases = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 构建响应数据
        data = []
        for database in databases:
            data.append({
                'id': database.id,
                'instance_id': database.instance_id,
                'name': database.name,
                'type': database.type,
                'host': database.host,
                'port': database.port,
                'status': database.status,
                'description': database.description,
                'creator': database.creator.username if database.creator else None,
                'created_at': database.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': database.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取数据库列表成功',
            'data': data,
            'total': total,
            'page': page,
            'page_size': page_size
        })
        
    async def get_database(self, instance_id):
        """获取单个数据库详情"""
        database = self.db.query(Database).filter(Database.instance_id == instance_id).first()
        
        if not database:
            self.write_json({
                'status': 'error',
                'message': '数据库不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = {
            'id': database.id,
            'instance_id': database.instance_id,
            'name': database.name,
            'type': database.type,
            'host': database.host,
            'port': database.port,
            'status': database.status,
            'description': database.description,
            'creator': database.creator.username if database.creator else None,
            'created_at': database.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': database.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取数据库详情成功',
            'data': data
        })
        
    async def post(self):
        """新增数据库"""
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
            
            # 检查数据库名称是否已存在
            if self.db.query(Database).filter(Database.name == data['name']).first():
                self.write_json({
                    'status': 'error',
                    'message': '数据库名称已存在'
                }, 400)
                return
            
            # 创建数据库实例
            database = Database(
                name=data['name'],
                type=data['type'],
                host=data['host'],
                port=data['port'],
                status=data.get('status', 'active'),
                description=data.get('description', ''),
                creator_id=current_user.id
            )
            
            # 保存到数据库
            self.db.add(database)
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'create',
                'database',
                database.id,
                database.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '数据库创建成功',
                'data': {
                    'id': database.id,
                    'instance_id': database.instance_id,
                    'name': database.name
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
                'message': f'创建数据库失败: {str(e)}'
            }, 500)
    
    async def put(self, instance_id):
        """更新数据库信息"""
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
            
            # 获取数据库实例
            database = self.db.query(Database).filter(Database.instance_id == instance_id).first()
            
            if not database:
                self.write_json({
                    'status': 'error',
                    'message': '数据库不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 更新字段
            if 'name' in data and data['name'] != database.name:
                # 检查新名称是否已存在
                if self.db.query(Database).filter(Database.name == data['name'], Database.instance_id != instance_id).first():
                    self.write_json({
                        'status': 'error',
                        'message': '数据库名称已存在'
                    }, 400)
                    return
                database.name = data['name']
            
            if 'type' in data:
                database.type = data['type']
            
            if 'host' in data:
                database.host = data['host']
            
            if 'port' in data:
                database.port = data['port']
            
            if 'status' in data:
                database.status = data['status']
            
            if 'description' in data:
                database.description = data['description']
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'database',
                database.id,
                database.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '数据库更新成功',
                'data': {
                    'id': database.id,
                    'instance_id': database.instance_id,
                    'name': database.name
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
                'message': f'更新数据库失败: {str(e)}'
            }, 500)
    
    async def delete(self, instance_id):
        """删除数据库"""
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
            
            # 获取数据库实例
            database = self.db.query(Database).filter(Database.instance_id == instance_id).first()
            
            if not database:
                self.write_json({
                    'status': 'error',
                    'message': '数据库不存在'
                }, 404)
                return
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'delete',
                'database',
                database.id,
                database.name,
                old_data=None,
                new_data=None,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 删除数据库
            self.db.delete(database)
            self.db.commit()
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '数据库删除成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'删除数据库失败: {str(e)}'
            }, 500)
