# 服务管理控制器
from tornado.web import RequestHandler
from model.service import Service
from model.resource import Database, Middleware, Domain, Storage
from model.user import User
from utils.audit import log_audit
from utils.db import get_db
from sqlalchemy import or_
import json

# 服务控制器类
class ServiceController(RequestHandler):
    """服务控制器"""
    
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
    
    async def get(self, instance_id=None, resource_instance_id=None):
        """获取服务列表、单个服务详情或服务关联的资源"""
        # 检查请求路径
        path = self.request.path
        
        # 检查是否请求服务关联的数据库
        if path.endswith('/databases'):
            await self.get_databases(instance_id)
            return
        
        # 检查是否请求服务关联的中间件
        if path.endswith('/middleware'):
            await self.get_middleware(instance_id)
            return
        
        # 检查是否请求服务关联的域名
        if path.endswith('/domains'):
            await self.get_domains(instance_id)
            return
        
        # 检查是否请求服务关联的存储
        if path.endswith('/storage'):
            await self.get_storage(instance_id)
            return
        
        # 检查是否请求单个服务详情
        if instance_id:
            await self.get_service(instance_id)
            return
            
        # 获取查询参数
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 10))
        search = self.get_argument('search', '')
        status = self.get_argument('status', '')
        
        # 构建查询
        query = self.db.query(Service)
        
        # 添加搜索条件
        if search:
            query = query.filter(Service.name.like(f'%{search}%'))
        
        if status:
            query = query.filter(Service.status == status)
        
        # 计算总数
        total = query.count()
        
        # 分页
        services = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 构建响应数据
        data = []
        for service in services:
            data.append({
                'id': service.id,
                'instance_id': service.instance_id,
                'name': service.name,
                'description': service.description,
                'status': service.status,
                'created_at': service.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': service.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取服务列表成功',
            'data': data,
            'total': total,
            'page': page,
            'page_size': page_size
        })
        
    async def get_service(self, instance_id):
        """获取单个服务详情"""
        service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
        
        if not service:
            self.write_json({
                'status': 'error',
                'message': '服务不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = {
            'id': service.id,
            'instance_id': service.instance_id,
            'name': service.name,
            'description': service.description,
            'status': service.status,
            'created_at': service.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': service.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
            'users': [{
                'id': user.id,
                'instance_id': user.instance_id,
                'name': user.name,
                'username': user.username
            } for user in service.users],
            'databases': [{
                'id': db.id,
                'instance_id': db.instance_id,
                'name': db.name,
                'type': db.type
            } for db in service.databases],
            'middleware': [{
                'id': mid.id,
                'instance_id': mid.instance_id,
                'name': mid.name,
                'type': mid.type
            } for mid in service.middleware],
            'domains': [{
                'id': dom.id,
                'instance_id': dom.instance_id,
                'name': dom.name
            } for dom in service.domains],
            'storage': [{
                'id': strg.id,
                'instance_id': strg.instance_id,
                'name': strg.name,
                'type': strg.type
            } for strg in service.storage]
        }
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取服务详情成功',
            'data': data
        })
    
    async def post(self, instance_id=None):
        """新增服务或关联资源到服务"""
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
        
        # 检查请求路径
        path = self.request.path
        
        # 检查是否请求关联数据库到服务
        if path.endswith('/databases'):
            await self.post_databases(instance_id, current_user)
            return
        
        # 检查是否请求关联中间件到服务
        if path.endswith('/middleware'):
            await self.post_middleware(instance_id, current_user)
            return
        
        # 检查是否请求关联域名到服务
        if path.endswith('/domains'):
            await self.post_domains(instance_id, current_user)
            return
        
        # 检查是否请求关联存储到服务
        if path.endswith('/storage'):
            await self.post_storage(instance_id, current_user)
            return
        
        # 新增服务
        try:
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
            
            # 检查服务名称是否已存在
            if self.db.query(Service).filter(Service.name == data['name']).first():
                self.write_json({
                    'status': 'error',
                    'message': '服务名称已存在'
                }, 400)
                return
            
            # 创建服务实例
            service = Service(
                name=data['name'],
                description=data.get('description', ''),
                status=data.get('status', 'active')
            )
            
            # 保存到数据库
            self.db.add(service)
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'create',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '服务创建成功',
                'data': {
                    'id': service.id,
                    'instance_id': service.instance_id,
                    'name': service.name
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
                'message': f'创建服务失败: {str(e)}'
            }, 500)
    
    async def put(self, instance_id):
        """更新服务信息"""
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
            
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 更新字段
            if 'name' in data and data['name'] != service.name:
                # 检查新名称是否已存在
                if self.db.query(Service).filter(Service.name == data['name'], Service.instance_id != instance_id).first():
                    self.write_json({
                        'status': 'error',
                        'message': '服务名称已存在'
                    }, 400)
                    return
                service.name = data['name']
            
            if 'description' in data:
                service.description = data['description']
            
            if 'status' in data:
                service.status = data['status']
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '服务更新成功',
                'data': {
                    'id': service.id,
                    'instance_id': service.instance_id,
                    'name': service.name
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
                'message': f'更新服务失败: {str(e)}'
            }, 500)
    
    async def delete(self, instance_id=None, resource_instance_id=None):
        """删除服务或取消服务与资源的关联"""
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
        
        # 检查请求路径
        path = self.request.path
        
        # 检查是否请求取消服务与数据库的关联
        if resource_instance_id and path.endswith(f'/databases/{resource_instance_id}'):
            await self.delete_databases(instance_id, resource_instance_id, current_user)
            return
        
        # 检查是否请求取消服务与中间件的关联
        if resource_instance_id and path.endswith(f'/middleware/{resource_instance_id}'):
            await self.delete_middleware(instance_id, resource_instance_id, current_user)
            return
        
        # 检查是否请求取消服务与域名的关联
        if resource_instance_id and path.endswith(f'/domains/{resource_instance_id}'):
            await self.delete_domains(instance_id, resource_instance_id, current_user)
            return
        
        # 检查是否请求取消服务与存储的关联
        if resource_instance_id and path.endswith(f'/storage/{resource_instance_id}'):
            await self.delete_storage(instance_id, resource_instance_id, current_user)
            return
        
        # 删除服务
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'delete',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'id': service.id,
                    'instance_id': service.instance_id,
                    'name': service.name
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 删除服务
            self.db.delete(service)
            self.db.commit()
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '服务删除成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'删除服务失败: {str(e)}'
            }, 500)
    
    # 服务与数据库关联相关接口
    async def get_databases(self, instance_id):
        """获取服务关联的数据库"""
        service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
        
        if not service:
            self.write_json({
                'status': 'error',
                'message': '服务不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = [{
            'id': db.id,
            'instance_id': db.instance_id,
            'name': db.name,
            'type': db.type
        } for db in service.databases]
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取服务关联的数据库成功',
            'data': data
        })
    
    async def post_databases(self, instance_id, current_user):
        """关联数据库到服务"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 验证必填字段
            if 'database_instance_ids' not in data or not isinstance(data['database_instance_ids'], list):
                self.write_json({
                    'status': 'error',
                    'message': '缺少必填字段: database_instance_ids'
                }, 400)
                return
            
            # 获取要关联的数据库
            databases = self.db.query(Database).filter(Database.instance_id.in_(data['database_instance_ids'])).all()
            
            if len(databases) != len(data['database_instance_ids']):
                self.write_json({
                    'status': 'error',
                    'message': '部分数据库不存在'
                }, 400)
                return
            
            # 关联数据库
            for database in databases:
                if database not in service.databases:
                    service.databases.append(database)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'associate_databases',
                    'database_instance_ids': data['database_instance_ids']
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '数据库关联成功'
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
                'message': f'数据库关联失败: {str(e)}'
            }, 500)
    
    async def delete_databases(self, instance_id, database_instance_id, current_user):
        """取消服务与数据库的关联"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取数据库实例
            database = self.db.query(Database).filter(Database.instance_id == database_instance_id).first()
            
            if not database:
                self.write_json({
                    'status': 'error',
                    'message': '数据库不存在'
                }, 404)
                return
            
            # 取消关联
            if database in service.databases:
                service.databases.remove(database)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'disassociate_database',
                    'database_instance_id': database_instance_id
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '数据库关联取消成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'取消数据库关联失败: {str(e)}'
            }, 500)
    
    # 服务与中间件关联相关接口
    async def get_middleware(self, instance_id):
        """获取服务关联的中间件"""
        service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
        
        if not service:
            self.write_json({
                'status': 'error',
                'message': '服务不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = [{
            'id': mid.id,
            'instance_id': mid.instance_id,
            'name': mid.name,
            'type': mid.type
        } for mid in service.middleware]
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取服务关联的中间件成功',
            'data': data
        })
    
    async def post_middleware(self, instance_id, current_user):
        """关联中间件到服务"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 验证必填字段
            if 'middleware_instance_ids' not in data or not isinstance(data['middleware_instance_ids'], list):
                self.write_json({
                    'status': 'error',
                    'message': '缺少必填字段: middleware_instance_ids'
                }, 400)
                return
            
            # 获取要关联的中间件
            middleware_list = self.db.query(Middleware).filter(Middleware.instance_id.in_(data['middleware_instance_ids'])).all()
            
            if len(middleware_list) != len(data['middleware_instance_ids']):
                self.write_json({
                    'status': 'error',
                    'message': '部分中间件不存在'
                }, 400)
                return
            
            # 关联中间件
            for middleware in middleware_list:
                if middleware not in service.middleware:
                    service.middleware.append(middleware)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'associate_middleware',
                    'middleware_instance_ids': data['middleware_instance_ids']
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '中间件关联成功'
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
                'message': f'中间件关联失败: {str(e)}'
            }, 500)
    
    async def delete_middleware(self, instance_id, middleware_instance_id, current_user):
        """取消服务与中间件的关联"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取中间件实例
            middleware = self.db.query(Middleware).filter(Middleware.instance_id == middleware_instance_id).first()
            
            if not middleware:
                self.write_json({
                    'status': 'error',
                    'message': '中间件不存在'
                }, 404)
                return
            
            # 取消关联
            if middleware in service.middleware:
                service.middleware.remove(middleware)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'disassociate_middleware',
                    'middleware_instance_id': middleware_instance_id
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '中间件关联取消成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'取消中间件关联失败: {str(e)}'
            }, 500)
    
    # 服务与域名关联相关接口
    async def get_domains(self, instance_id):
        """获取服务关联的域名"""
        service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
        
        if not service:
            self.write_json({
                'status': 'error',
                'message': '服务不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = [{
            'id': dom.id,
            'instance_id': dom.instance_id,
            'name': dom.name
        } for dom in service.domains]
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取服务关联的域名成功',
            'data': data
        })
    
    async def post_domains(self, instance_id, current_user):
        """关联域名到服务"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 验证必填字段
            if 'domain_instance_ids' not in data or not isinstance(data['domain_instance_ids'], list):
                self.write_json({
                    'status': 'error',
                    'message': '缺少必填字段: domain_instance_ids'
                }, 400)
                return
            
            # 获取要关联的域名
            domains = self.db.query(Domain).filter(Domain.instance_id.in_(data['domain_instance_ids'])).all()
            
            if len(domains) != len(data['domain_instance_ids']):
                self.write_json({
                    'status': 'error',
                    'message': '部分域名不存在'
                }, 400)
                return
            
            # 关联域名
            for domain in domains:
                if domain not in service.domains:
                    service.domains.append(domain)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'associate_domains',
                    'domain_instance_ids': data['domain_instance_ids']
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '域名关联成功'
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
                'message': f'域名关联失败: {str(e)}'
            }, 500)
    
    async def delete_domains(self, instance_id, domain_instance_id, current_user):
        """取消服务与域名的关联"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取域名实例
            domain = self.db.query(Domain).filter(Domain.instance_id == domain_instance_id).first()
            
            if not domain:
                self.write_json({
                    'status': 'error',
                    'message': '域名不存在'
                }, 404)
                return
            
            # 取消关联
            if domain in service.domains:
                service.domains.remove(domain)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'disassociate_domain',
                    'domain_instance_id': domain_instance_id
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '域名关联取消成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'取消域名关联失败: {str(e)}'
            }, 500)
    
    # 服务与存储关联相关接口
    async def get_storage(self, instance_id):
        """获取服务关联的存储"""
        service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
        
        if not service:
            self.write_json({
                'status': 'error',
                'message': '服务不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = [{
            'id': strg.id,
            'instance_id': strg.instance_id,
            'name': strg.name,
            'type': strg.type
        } for strg in service.storage]
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取服务关联的存储成功',
            'data': data
        })
    
    async def post_storage(self, instance_id, current_user):
        """关联存储到服务"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 验证必填字段
            if 'storage_instance_ids' not in data or not isinstance(data['storage_instance_ids'], list):
                self.write_json({
                    'status': 'error',
                    'message': '缺少必填字段: storage_instance_ids'
                }, 400)
                return
            
            # 获取要关联的存储
            storage_list = self.db.query(Storage).filter(Storage.instance_id.in_(data['storage_instance_ids'])).all()
            
            if len(storage_list) != len(data['storage_instance_ids']):
                self.write_json({
                    'status': 'error',
                    'message': '部分存储不存在'
                }, 400)
                return
            
            # 关联存储
            for storage in storage_list:
                if storage not in service.storage:
                    service.storage.append(storage)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'associate_storage',
                    'storage_instance_ids': data['storage_instance_ids']
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '存储关联成功'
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
                'message': f'存储关联失败: {str(e)}'
            }, 500)
    
    async def delete_storage(self, instance_id, storage_instance_id, current_user):
        """取消服务与存储的关联"""
        try:
            # 获取服务实例
            service = self.db.query(Service).filter(Service.instance_id == instance_id).first()
            
            if not service:
                self.write_json({
                    'status': 'error',
                    'message': '服务不存在'
                }, 404)
                return
            
            # 获取存储实例
            storage = self.db.query(Storage).filter(Storage.instance_id == storage_instance_id).first()
            
            if not storage:
                self.write_json({
                    'status': 'error',
                    'message': '存储不存在'
                }, 404)
                return
            
            # 取消关联
            if storage in service.storage:
                service.storage.remove(storage)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'service',
                service.id,
                service.name,
                old_data=None,
                new_data={
                    'action': 'disassociate_storage',
                    'storage_instance_id': storage_instance_id
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '存储关联取消成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'取消存储关联失败: {str(e)}'
            }, 500)
