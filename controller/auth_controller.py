# 用户权限管理控制器
from tornado.web import RequestHandler
from model.user import User, Role, Permission
from utils.auth import create_access_token, get_current_user, check_permission
from utils.audit import log_audit
from utils.db import get_db
import json

# 认证控制器类
class AuthController(RequestHandler):
    """认证控制器"""
    
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    async def post(self):
        """用户登录"""
        # 获取请求数据
        try:
            # 尝试解析JSON数据
            data = json.loads(self.request.body)
            username = data.get('username')
            password = data.get('password')
        except json.JSONDecodeError:
            # 如果不是JSON数据，尝试从表单获取
            username = self.get_argument('username', '')
            password = self.get_argument('password', '')
        
        # 验证用户名和密码
        user = self.db.query(User).filter(User.username == username).first()
        if not user or not user.verify_password(password):
            self.write_json({
                'status': 'error',
                'message': '用户名或密码错误'
            }, 401)
            return
        
        # 检查用户状态
        if user.status != 'active':
            self.write_json({
                'status': 'error',
                'message': '用户已被禁用'
            }, 403)
            return
        
        # 创建访问令牌
        access_token = create_access_token(data={'sub': user.username})
        
        # 记录审计日志
        log_audit(
            self.db,
            user,
            'login',
            'user',
            user.id,
            user.username,
            ip_address=self.request.remote_ip,
            user_agent=self.request.headers.get('User-Agent')
        )
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '登录成功',
            'data': {
                'access_token': access_token,
                'token_type': 'bearer',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'name': user.name,
                    'role': user.role.name
                }
            }
        })
    

    
    def write_json(self, data, status_code=200):
        """返回JSON响应"""
        self.set_header('Content-Type', 'application/json')
        self.set_status(status_code)
        self.write(json.dumps(data, ensure_ascii=False))

# 用户控制器类
class UserController(RequestHandler):
    """用户控制器"""
    
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    async def get(self, user_id=None):
        """获取用户列表或用户详情"""
        # 获取当前用户
        token = self.request.headers.get('Authorization', '').replace('Bearer ', '')
        current_user = get_current_user(token, self.db)
        
        # 检查权限
        if not check_permission(current_user, 'user_view'):
            self.write_json({
                'status': 'error',
                'message': '无权限查看用户列表'
            }, 403)
            return
        
        # 如果提供了用户ID，获取单个用户详情
        if user_id:
            try:
                user_id = int(user_id)
                user = self.db.query(User).filter(User.id == user_id).first()
                
                if not user:
                    self.write_json({
                        'status': 'error',
                        'message': '用户不存在'
                    }, 404)
                    return
                
                # 构建响应数据
                user_data = {
                    'id': user.id,
                    'username': user.username,
                    'name': user.name,
                    'email': user.email,
                    'role_id': user.role_id,
                    'role_name': user.role.name,
                    'status': user.status,
                    'created_at': user.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'updated_at': user.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                self.write_json({
                    'status': 'ok',
                    'message': '获取用户详情成功',
                    'data': user_data
                })
            except ValueError:
                self.write_json({
                    'status': 'error',
                    'message': '无效的用户ID'
                }, 400)
                return
            return
        
        # 获取用户列表
        # 获取查询参数
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 10))
        search = self.get_argument('search', '')
        role_id = self.get_argument('role_id', '')
        status = self.get_argument('status', '')
        
        # 构建查询
        query = self.db.query(User)
        
        # 添加过滤条件
        if search:
            query = query.filter(User.username.like(f'%{search}%'))
        
        if role_id:
            query = query.filter(User.role_id == int(role_id))
        
        if status:
            query = query.filter(User.status == status)
        
        # 计算总数
        total = query.count()
        
        # 分页
        users = query.offset((page - 1) * page_size).limit(page_size).all()
        
        # 构建响应数据
        data = []
        for user in users:
            data.append({
                'id': user.id,
                'username': user.username,
                'name': user.name,
                'email': user.email,
                'role_id': user.role_id,
                'role_name': user.role.name,
                'status': user.status,
                'created_at': user.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': user.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # 返回响应
        self.write_json({
            'status': 'ok',
            'message': '获取用户列表成功',
            'data': data,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    
    async def post(self):
        """创建用户"""
        # 获取当前用户
        token = self.request.headers.get('Authorization', '').replace('Bearer ', '')
        current_user = get_current_user(token, self.db)
        
        # 检查权限
        if not check_permission(current_user, 'user_create'):
            self.write_json({
                'status': 'error',
                'message': '无权限创建用户'
            }, 403)
            return
        
        # 获取请求数据
        try:
            data = json.loads(self.request.body)
        except json.JSONDecodeError:
            self.write_json({
                'status': 'error',
                'message': '无效的JSON数据'
            }, 400)
            return
        
        # 验证数据
        username = data.get('username')
        password = data.get('password')
        name = data.get('name')
        email = data.get('email')
        role_id = data.get('role_id')
        status = data.get('status', 'active')
        
        if not all([username, password, name, email, role_id]):
            self.write_json({
                'status': 'error',
                'message': '缺少必要字段'
            }, 400)
            return
        
        # 检查用户名是否已存在
        existing_user = self.db.query(User).filter(User.username == username).first()
        if existing_user:
            self.write_json({
                'status': 'error',
                'message': '用户名已存在'
            }, 400)
            return
        
        # 检查邮箱是否已存在
        existing_email = self.db.query(User).filter(User.email == email).first()
        if existing_email:
            self.write_json({
                'status': 'error',
                'message': '邮箱已存在'
            }, 400)
            return
        
        # 创建新用户
        try:
            # 生成密码哈希
            hashed_password = User.hash_password(password)
            
            # 创建用户实例
            new_user = User(
                username=username,
                password=hashed_password,
                name=name,
                email=email,
                role_id=role_id,
                status=status
            )
            
            # 保存到数据库
            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)
            
            # 记录审计日志
            log_audit(
                self.db,
                current_user,
                'create',
                'user',
                new_user.id,
                new_user.username,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回成功响应
            self.write_json({
                'status': 'ok',
                'message': '用户创建成功',
                'data': {
                    'id': new_user.id,
                    'username': new_user.username,
                    'name': new_user.name,
                    'email': new_user.email,
                    'role_id': new_user.role_id,
                    'role_name': new_user.role.name,
                    'status': new_user.status,
                    'created_at': new_user.created_at.strftime('%Y-%m-%d %H:%M:%S')
                }
            })
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'创建用户失败: {str(e)}'
            }, 500)
            return
    
    async def put(self, user_id):
        """更新用户"""
        # 获取当前用户
        token = self.request.headers.get('Authorization', '').replace('Bearer ', '')
        current_user = get_current_user(token, self.db)
        
        # 检查权限
        if not check_permission(current_user, 'user_edit'):
            self.write_json({
                'status': 'error',
                'message': '无权限编辑用户'
            }, 403)
            return
        
        try:
            user_id = int(user_id)
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                self.write_json({
                    'status': 'error',
                    'message': '用户不存在'
                }, 404)
                return
            
            # 获取请求数据
            try:
                data = json.loads(self.request.body)
            except json.JSONDecodeError:
                self.write_json({
                    'status': 'error',
                    'message': '无效的JSON数据'
                }, 400)
                return
            
            # 更新用户数据
            if 'name' in data:
                user.name = data['name']
            if 'email' in data:
                # 检查邮箱是否已被其他用户使用
                existing_email = self.db.query(User).filter(User.email == data['email'], User.id != user_id).first()
                if existing_email:
                    self.write_json({
                        'status': 'error',
                        'message': '邮箱已被其他用户使用'
                    }, 400)
                    return
                user.email = data['email']
            if 'role_id' in data:
                user.role_id = data['role_id']
            if 'status' in data:
                user.status = data['status']
            if 'password' in data and data['password']:
                user.password = User.hash_password(data['password'])
            
            # 保存到数据库
            self.db.commit()
            self.db.refresh(user)
            
            # 记录审计日志
            log_audit(
                self.db,
                current_user,
                'update',
                'user',
                user.id,
                user.username,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回成功响应
            self.write_json({
                'status': 'ok',
                'message': '用户更新成功',
                'data': {
                    'id': user.id,
                    'username': user.username,
                    'name': user.name,
                    'email': user.email,
                    'role_id': user.role_id,
                    'role_name': user.role.name,
                    'status': user.status,
                    'created_at': user.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'updated_at': user.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                }
            })
        except ValueError:
            self.write_json({
                'status': 'error',
                'message': '无效的用户ID'
            }, 400)
            return
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'更新用户失败: {str(e)}'
            }, 500)
            return
    
    async def delete(self, user_id):
        """删除用户"""
        # 获取当前用户
        token = self.request.headers.get('Authorization', '').replace('Bearer ', '')
        current_user = get_current_user(token, self.db)
        
        # 检查权限
        if not check_permission(current_user, 'user_delete'):
            self.write_json({
                'status': 'error',
                'message': '无权限删除用户'
            }, 403)
            return
        
        try:
            user_id = int(user_id)
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                self.write_json({
                    'status': 'error',
                    'message': '用户不存在'
                }, 404)
                return
            
            # 不能删除自己
            if user.id == current_user.id:
                self.write_json({
                    'status': 'error',
                    'message': '不能删除自己'
                }, 400)
                return
            
            # 保存用户名用于审计日志
            username = user.username
            
            # 删除用户
            self.db.delete(user)
            self.db.commit()
            
            # 记录审计日志
            log_audit(
                self.db,
                current_user,
                'delete',
                'user',
                user_id,
                username,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回成功响应
            self.write_json({
                'status': 'ok',
                'message': '用户删除成功'
            })
        except ValueError:
            self.write_json({
                'status': 'error',
                'message': '无效的用户ID'
            }, 400)
            return
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'删除用户失败: {str(e)}'
            }, 500)
            return
    
    def write_json(self, data, status_code=200):
        """返回JSON响应"""
        self.set_header('Content-Type', 'application/json')
        self.set_status(status_code)
        self.write(json.dumps(data, ensure_ascii=False))
