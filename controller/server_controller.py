# 服务器管理控制器
from tornado.web import RequestHandler
from model.server import Server, ServerGroup
from utils.audit import log_audit
from utils.db import get_db
from sqlalchemy import or_
import json

# 服务器控制器类
class ServerController(RequestHandler):
    """服务器控制器"""
    
    def initialize(self):
        """初始化"""
        self.db = next(get_db())
    
    def on_finish(self):
        """请求结束后关闭数据库连接"""
        self.db.close()
    
    async def get(self, server_id=None):
        """获取服务器列表、分组列表或单个服务器详情"""
        try:
            # 检查是否请求分组列表
            if self.request.path.endswith('/groups'):
                await self.get_groups()
                return
            
            # 检查是否请求单个服务器详情
            if server_id:
                await self.get_server(server_id)
                return
                
            # 获取查询参数
            page = int(self.get_argument('page', 1))
            page_size = int(self.get_argument('page_size', 10))
            search = self.get_argument('search', '')
            group_id = self.get_argument('group_id', '')
            status = self.get_argument('status', '')
            
            # 构建查询，加载creator信息
            from model.user import User
            query = self.db.query(Server).outerjoin(User, Server.creator_id == User.id)
            
            # 添加搜索条件
            if search:
                query = query.filter(
                    or_(
                        Server.hostname.like(f'%{search}%'),
                        Server.ip_address.like(f'%{search}%')
                    )
                )
            
            if group_id:
                query = query.filter(Server.group_id == int(group_id))
            
            if status:
                query = query.filter(Server.status == status)
            
            # 计算总数
            total = query.count()
            
            # 分页
            servers = query.offset((page - 1) * page_size).limit(page_size).all()
            
            # 构建响应数据
            data = []
            for server in servers:
                data.append({
                    'id': server.id,
                    'instance_id': server.instance_id,
                    'hostname': server.hostname,
                    'ip_address': server.ip_address,
                    'os_type': server.os_type,
                    'os_version': server.os_version,
                    'cpu_model': server.cpu_model,
                    'cpu_cores': server.cpu_cores,
                    'memory': server.memory,
                    'disk_capacity': server.disk_capacity,
                    'status': server.status,
                    'group_id': server.group_id,
                    'creator': server.creator.username if server.creator else None,
                    'created_at': server.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'updated_at': server.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '获取服务器列表成功',
                'data': data,
                'total': total,
                'page': page,
                'page_size': page_size
            })
        except Exception as e:
            self.write_json({
                'status': 'error',
                'message': f'获取服务器信息失败: {str(e)}'
            }, 500)
        
    async def get_server(self, server_id):
        """获取单个服务器详情"""
        try:
            server = self.db.query(Server).filter(Server.instance_id == server_id).first()
            
            if not server:
                self.write_json({
                    'status': 'error',
                    'message': '服务器不存在'
                }, 404)
                return
            
            # 构建响应数据
            data = {
                'id': server.id,
                'instance_id': server.instance_id,
                'hostname': server.hostname,
                'ip_address': server.ip_address,
                'os_type': server.os_type,
                'os_version': server.os_version,
                'cpu_model': server.cpu_model,
                'cpu_cores': server.cpu_cores,
                'memory': server.memory,
                'disk_capacity': server.disk_capacity,
                'status': server.status,
                'group_id': server.group_id,
                'created_at': server.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': server.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '获取服务器详情成功',
                'data': data
            })
        except Exception as e:
            self.write_json({
                'status': 'error',
                'message': f'获取服务器详情失败: {str(e)}'
            }, 500)
        
    async def put(self, server_id):
        """更新服务器信息"""
        try:
            server = self.db.query(Server).filter(Server.instance_id == server_id).first()
            
            if not server:
                self.write_json({
                    'status': 'error',
                    'message': '服务器不存在'
                }, 404)
                return
            
            # 获取请求数据
            data = json.loads(self.request.body)
            
            # 保存原始数据用于审计日志
            old_data = {
                'hostname': server.hostname,
                'ip_address': server.ip_address,
                'os_type': server.os_type,
                'os_version': server.os_version,
                'cpu_model': server.cpu_model,
                'cpu_cores': server.cpu_cores,
                'memory': server.memory,
                'disk_capacity': server.disk_capacity,
                'status': server.status,
                'group_id': server.group_id
            }
            
            # 更新服务器信息
            server.hostname = data.get('hostname', server.hostname)
            server.ip_address = data.get('ip_address', server.ip_address)
            server.os_type = data.get('os_type', server.os_type)
            server.os_version = data.get('os_version', server.os_version)
            server.cpu_model = data.get('cpu_model', server.cpu_model)
            server.cpu_cores = data.get('cpu_cores', server.cpu_cores)
            server.memory = data.get('memory', server.memory)
            server.disk_capacity = data.get('disk_capacity', server.disk_capacity)
            server.status = data.get('status', server.status)
            server.group_id = data.get('group_id', server.group_id)
            
            # 保存到数据库
            self.db.commit()
            
            # 记录审计日志
            log_audit(
                self.db,
                self.current_user,
                'update',
                'server',
                server.id,
                server.hostname,
                old_data=old_data,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '更新服务器成功',
                'data': {
                    'id': server.id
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
                'message': f'更新服务器失败: {str(e)}'
            }, 500)
        
    async def delete(self, server_id):
        """删除服务器"""
        try:
            server = self.db.query(Server).filter(Server.instance_id == server_id).first()
            
            if not server:
                self.write_json({
                    'status': 'error',
                    'message': '服务器不存在'
                }, 404)
                return
            
            # 保存原始数据用于审计日志
            old_data = {
                'hostname': server.hostname,
                'ip_address': server.ip_address,
                'os_type': server.os_type,
                'os_version': server.os_version,
                'cpu_model': server.cpu_model,
                'cpu_cores': server.cpu_cores,
                'memory': server.memory,
                'disk_capacity': server.disk_capacity,
                'status': server.status,
                'group_id': server.group_id
            }
            
            # 删除服务器
            self.db.delete(server)
            self.db.commit()
            
            # 记录审计日志
            log_audit(
                self.db,
                self.current_user,
                'delete',
                'server',
                server.id,
                server.hostname,
                old_data=old_data,
                new_data=None,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '删除服务器成功'
            })
        except Exception as e:
            self.db.rollback()
            self.write_json({
                'status': 'error',
                'message': f'删除服务器失败: {str(e)}'
            }, 500)
    
    async def get_groups(self):
        """获取服务器分组列表"""
        try:
            groups = self.db.query(ServerGroup).all()
            
            data = []
            for group in groups:
                data.append({
                    'id': group.id,
                    'instance_id': group.instance_id,
                    'name': group.name,
                    'description': group.description,
                    'created_at': group.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'server_count': len(group.servers)
                })
            
            self.write_json({
                'status': 'ok',
                'message': '获取服务器分组列表成功',
                'data': data
            })
        except Exception as e:
            self.write_json({
                'status': 'error',
                'message': f'获取服务器分组列表失败: {str(e)}'
            }, 500)
    
    async def post(self):
        """创建服务器"""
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
            required_fields = ['hostname', 'ip_address', 'os_type', 'os_version', 'cpu_model', 'cpu_cores', 'memory', 'disk_capacity']
            for field in required_fields:
                if field not in data or not data[field]:
                    self.write_json({
                        'status': 'error',
                        'message': f'缺少必填字段: {field}'
                    }, 400)
                    return
            
            # 创建服务器
            server = Server(
                hostname=data['hostname'],
                ip_address=data['ip_address'],
                os_type=data['os_type'],
                os_version=data['os_version'],
                cpu_model=data['cpu_model'],
                cpu_cores=data['cpu_cores'],
                memory=data['memory'],
                disk_capacity=data['disk_capacity'],
                status=data.get('status', 'active'),
                group_id=data.get('group_id'),
                creator_id=current_user.id
            )
            
            # 保存到数据库
            self.db.add(server)
            self.db.commit()
            
            # 记录审计日志
            log_audit(
                self.db,
                current_user,
                'create',
                'server',
                server.id,
                server.hostname,
                old_data=None,
                new_data=data,
                ip_address=self.request.remote_ip,
                user_agent=self.request.headers.get('User-Agent')
            )
            
            # 返回响应
            self.write_json({
                'status': 'ok',
                'message': '创建服务器成功',
                'data': {
                    'id': server.id,
                    'instance_id': server.instance_id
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
                'message': f'创建服务器失败: {str(e)}'
            }, 500)
    
    def write_json(self, data, status_code=200):
        """返回JSON响应"""
        self.set_header('Content-Type', 'application/json')
        self.set_status(status_code)
        self.write(json.dumps(data, ensure_ascii=False))
