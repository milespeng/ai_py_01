# 存储管理控制器
from tornado.web import RequestHandler
from model.resource import Storage
from utils.audit import log_audit
from utils.db import get_db
from sqlalchemy import or_
import json

# 存储控制器类
class StorageController(RequestHandler):
    """存储控制器"""
    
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
        """获取存储列表或单个存储详情"""
        # 检查是否请求单个存储详情
        if instance_id:
            await self.get_storage(instance_id)
            return
            
        # 获取查询参数
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 10))
        search = self.get_argument('search', '')
        type = self.get_argument('type', '')
        status = self.get_argument('status', '')
        
        # 构建查询，加载creator信息
        from model.user import User
        query = self.db.query(Storage).outerjoin(User, Storage.creator_id == User.id)
        
        # 添加搜索条件
        if search:
            query = query.filter(
                or_(
                    Storage.name.like(f'%{search}%'),
                    Storage.path.like(f'%{search}%')
                )
            )
        
        if type:
            query = query.filter(Storage.type == type)
        
        if status:
            query = query.filter(Storage.status == status)
        
        # 计算总数
        total = query.count()
        
        # 分页
        storage_list = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 构建响应数据
        data = []
        for storage in storage_list:
            data.append({
                'id': storage.id,
                'instance_id': storage.instance_id,
                'name': storage.name,
                'type': storage.type,
                'path': storage.path,
                'capacity': storage.capacity,
                'status': storage.status,
                'description': storage.description,
                'creator': storage.creator.username if storage.creator else None,
                'created_at': storage.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': storage.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取存储列表成功',
            'data': data,
            'total': total,
            'page': page,
            'page_size': page_size
        })
        
    async def get_storage(self, instance_id):
        """获取单个存储详情"""
        storage = self.db.query(Storage).filter(Storage.instance_id == instance_id).first()
        
        if not storage:
            self.write_json({
                'status': 'error',
                'message': '存储不存在'
            }, 404)
            return
        
        # 构建响应数据
        data = {
            'id': storage.id,
            'instance_id': storage.instance_id,
            'name': storage.name,
            'type': storage.type,
            'path': storage.path,
            'capacity': storage.capacity,
            'status': storage.status,
            'description': storage.description,
            'creator': storage.creator.username if storage.creator else None,
            'created_at': storage.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': storage.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取存储详情成功',
            'data': data
        })
        
    async def post(self):
        """新增存储"""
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
            required_fields = ['name', 'type', 'path', 'capacity']
            for field in required_fields:
                if field not in data or not data[field]:
                    self.write_json({
                        'status': 'error',
                        'message': f'缺少必填字段: {field}'
                    }, 400)
                    return
            
            # 检查存储名称是否已存在
            if self.db.query(Storage).filter(Storage.name == data['name']).first():
                self.write_json({
                    'status': 'error',
                    'message': '存储名称已存在'
                }, 400)
                return
            
            # 创建存储实例
            storage = Storage(
                name=data['name'],
                type=data['type'],
                path=data['path'],
                capacity=data['capacity'],
                status=data.get('status', 'active'),
                description=data.get('description', ''),
                creator_id=current_user.id
            )
            
            # 保存到数据库
            self.db.add(storage)
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'create',
                'storage',
                storage.id,
                storage.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '存储创建成功',
                'data': {
                    'id': storage.id,
                    'instance_id': storage.instance_id,
                    'name': storage.name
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
                'message': f'创建存储失败: {str(e)}'
            }, 500)
    
    async def put(self, instance_id):
        """更新存储信息"""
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
            
            # 获取存储实例
            storage = self.db.query(Storage).filter(Storage.instance_id == instance_id).first()
            
            if not storage:
                self.write_json({
                    'status': 'error',
                    'message': '存储不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 更新字段
            if 'name' in data and data['name'] != storage.name:
                # 检查新名称是否已存在
                if self.db.query(Storage).filter(Storage.name == data['name'], Storage.instance_id != instance_id).first():
                    self.write_json({
                        'status': 'error',
                        'message': '存储名称已存在'
                    }, 400)
                    return
                storage.name = data['name']
            
            if 'type' in data:
                storage.type = data['type']
            
            if 'path' in data:
                storage.path = data['path']
            
            if 'capacity' in data:
                storage.capacity = data['capacity']
            
            if 'status' in data:
                storage.status = data['status']
            
            if 'description' in data:
                storage.description = data['description']
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'update',
                'storage',
                storage.id,
                storage.name,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '存储更新成功',
                'data': {
                    'id': storage.id,
                    'instance_id': storage.instance_id,
                    'name': storage.name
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
                'message': f'更新存储失败: {str(e)}'
            }, 500)
    
    async def delete(self, instance_id):
        """删除存储"""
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
            
            # 获取存储实例
            storage = self.db.query(Storage).filter(Storage.instance_id == instance_id).first()
            
            if not storage:
                self.write_json({
                    'status': 'error',
                    'message': '存储不存在'
                }, 404)
                return
            
            # 记录审计日志
            from utils.audit import log_audit
            log_audit(
                self.db,
                current_user,
                'delete',
                'storage',
                storage.id,
                storage.name,
                old_data=None,
                new_data={
                    'id': storage.id,
                    'instance_id': storage.instance_id,
                    'name': storage.name
                },
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 删除存储
            self.db.delete(storage)
            self.db.commit()
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '存储删除成功'
            })
            
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'删除存储失败: {str(e)}'
            }, 500)
