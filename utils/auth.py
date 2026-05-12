# 权限管理模块
import jwt
from datetime import datetime, timedelta
from typing import Optional
from config import get_config
from model.user import User

# 获取配置
config = get_config()

# JWT相关配置
JWT_SECRET_KEY = config.SECRET_KEY
JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = config.PERMISSION_CONFIG['token_expire_hours'] * 60

# 创建访问令牌
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建JWT访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt

# 验证访问令牌
def verify_access_token(token: str) -> dict:
    """验证JWT访问令牌"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise Exception("Token已过期")
    except jwt.InvalidTokenError:
        raise Exception("无效的Token")

# 权限检查
def check_permission(user: User, permission_name: str) -> bool:
    """检查用户是否具有指定权限"""
    # 如果是admin角色，直接返回True
    if user.role and user.role.name == "admin":
        return True
    
    # 检查用户角色是否具有该权限
    if user.role:
        for permission in user.role.permissions:
            if permission.name == permission_name:
                return True
    
    return False

# 获取当前用户
def get_current_user(token: str, db) -> User:
    """从JWT令牌获取当前用户"""
    payload = verify_access_token(token)
    username: str = payload.get("sub")
    if username is None:
        raise Exception("Token中没有用户名")
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise Exception("用户不存在")
    
    if user.status != "active":
        raise Exception("用户已被禁用")
    
    return user

# 权限装饰器
from functools import wraps
from tornado.web import RequestHandler

def require_permission(permission_name: str):
    """权限检查装饰器"""
    def decorator(method):
        @wraps(method)
        async def wrapper(self: RequestHandler, *args, **kwargs):
            # 从请求头获取令牌
            auth_header = self.request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                self.write({
                    'success': False,
                    'message': '缺少认证令牌'
                })
                return
            
            token = auth_header.split('Bearer ')[1]
            
            try:
                # 获取当前用户
                current_user = get_current_user(token, self.db)
                
                # 检查权限
                if not check_permission(current_user, permission_name):
                    self.write({
                        'success': False,
                        'message': '无权限执行此操作'
                    })
                    return
                
                # 将当前用户保存到请求对象中
                self.current_user = current_user
                
                # 执行原方法
                await method(self, *args, **kwargs)
            except Exception as e:
                self.write({
                    'success': False,
                    'message': f'权限检查失败: {str(e)}'
                })
        return wrapper
    return decorator
