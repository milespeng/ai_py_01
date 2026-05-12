# 数据库连接模块
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import get_config

# 获取配置
config = get_config()

# 创建数据库连接字符串
DATABASE_URL = f"mysql+pymysql://{config.DATABASE_USER}:{config.DATABASE_PASSWORD}@{config.DATABASE_HOST}:{config.DATABASE_PORT}/{config.DATABASE_NAME}?charset={config.DATABASE_CHARSET}"

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    pool_size=config.DATABASE_POOL_SIZE,
    max_overflow=config.DATABASE_MAX_OVERFLOW,
    echo=False  # 生产环境设为False，开发环境可设为True
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()

# 获取数据库会话
def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 初始化数据库
def init_db():
    """初始化数据库，创建所有表和默认数据"""
    # 导入所有模型，确保它们被Base.metadata包含
    from model.server import Server, ServerGroup
    from model.resource import Database, Middleware, Domain, Storage
    from model.monitoring import MonitoringData
    from model.alert import AlertRule, Alert
    from model.user import User, Role, Permission, RolePermission
    from model.audit import AuditLog
    from model.service import Service
    from sqlalchemy import text
    
    # 禁用外键约束
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        conn.commit()
    
    # 删除所有表（如果存在）
    Base.metadata.drop_all(bind=engine)
    
    # 启用外键约束
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    # 创建会话
    db = SessionLocal()
    
    try:
        # 创建默认角色
        admin_role = Role(name='admin', description='系统管理员')
        user_role = Role(name='user', description='普通用户')
        db.add_all([admin_role, user_role])
        db.commit()
        
        # 创建默认权限
        permissions = [
            Permission(name='user_view', description='查看用户'),
            Permission(name='user_create', description='创建用户'),
            Permission(name='user_edit', description='编辑用户'),
            Permission(name='user_delete', description='删除用户'),
            Permission(name='server_view', description='查看服务器'),
            Permission(name='server_edit', description='编辑服务器'),
            Permission(name='server_delete', description='删除服务器'),
            Permission(name='alert_view', description='查看告警'),
            Permission(name='alert_rule_edit', description='编辑告警规则'),
            Permission(name='audit_view', description='查看审计日志'),
            Permission(name='export_audit', description='导出审计日志'),
        ]
        db.add_all(permissions)
        db.commit()
        
        # 为管理员角色分配所有权限
        for permission in permissions:
            admin_role.permissions.append(permission)
        
        # 为普通用户分配查看权限
        user_view_permissions = [p for p in permissions if 'view' in p.name]
        for permission in user_view_permissions:
            user_role.permissions.append(permission)
        
        db.commit()
        
        # 创建默认管理员用户
        admin_user = User(
            username='admin',
            password=User.hash_password('admin123'),
            email='admin@example.com',
            name='管理员',
            role_id=admin_role.id,
            status='active'
        )
        db.add(admin_user)
        
        # 创建默认普通用户
        normal_user = User(
            username='user',
            password=User.hash_password('user123'),
            email='user@example.com',
            name='普通用户',
            role_id=user_role.id,
            status='active'
        )
        db.add(normal_user)
        
        db.commit()
        
        print("默认用户和角色已创建成功")
        print("管理员用户: admin/admin123")
        print("普通用户: user/user123")
        
    except Exception as e:
        print(f"初始化默认数据失败: {e}")
        db.rollback()
    finally:
        db.close()
