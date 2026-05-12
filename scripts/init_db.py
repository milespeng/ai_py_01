# 数据库初始化脚本
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db import init_db, get_db
from model.user import User, Role, Permission
from sqlalchemy.orm import Session

# 默认权限列表
default_permissions = [
    {"name": "server_view", "description": "查看服务器列表"},
    {"name": "server_create", "description": "创建服务器"},
    {"name": "server_edit", "description": "编辑服务器"},
    {"name": "server_delete", "description": "删除服务器"},
    {"name": "alert_view", "description": "查看告警"},
    {"name": "alert_acknowledge", "description": "确认告警"},
    {"name": "alert_resolve", "description": "解决告警"},
    {"name": "alert_rule_view", "description": "查看告警规则"},
    {"name": "alert_rule_edit", "description": "编辑告警规则"},
    {"name": "user_view", "description": "查看用户列表"},
    {"name": "user_create", "description": "创建用户"},
    {"name": "user_edit", "description": "编辑用户"},
    {"name": "user_delete", "description": "删除用户"},
    {"name": "role_view", "description": "查看角色列表"},
    {"name": "role_create", "description": "创建角色"},
    {"name": "role_edit", "description": "编辑角色"},
    {"name": "role_delete", "description": "删除角色"},
    {"name": "audit_view", "description": "查看审计日志"},
]

# 默认角色权限映射
default_role_permissions = {
    "admin": [p["name"] for p in default_permissions],  # 管理员拥有所有权限
    "operator": [
        "server_view", "server_create", "server_edit",
        "alert_view", "alert_acknowledge", "alert_resolve",
        "alert_rule_view"
    ],  # 操作员权限
    "viewer": ["server_view", "alert_view", "alert_rule_view"]  # 查看员权限
}

# 初始化数据库
def main():
    """主函数"""
    print("开始初始化数据库...")
    
    # 初始化数据库表
    init_db()
    print("✓ 数据库表创建完成")
    
    # 获取数据库会话
    db: Session = next(get_db())
    
    try:
        # 初始化权限
        print("\n初始化权限...")
        for perm_data in default_permissions:
            # 检查权限是否已存在
            existing_perm = db.query(Permission).filter(Permission.name == perm_data["name"]).first()
            if not existing_perm:
                perm = Permission(
                    name=perm_data["name"],
                    description=perm_data["description"]
                )
                db.add(perm)
                print(f"  ✓ 创建权限: {perm_data['name']}")
            else:
                print(f"  ✓ 权限已存在: {perm_data['name']}")
        db.commit()
        print("✓ 权限初始化完成")
        
        # 初始化角色
        print("\n初始化角色...")
        for role_name, perm_names in default_role_permissions.items():
            # 检查角色是否已存在
            existing_role = db.query(Role).filter(Role.name == role_name).first()
            if not existing_role:
                role = Role(
                    name=role_name,
                    description=f"{role_name}角色"
                )
                db.add(role)
                db.flush()
                
                # 分配权限
                for perm_name in perm_names:
                    perm = db.query(Permission).filter(Permission.name == perm_name).first()
                    if perm:
                        role.permissions.append(perm)
                
                db.commit()
                print(f"  ✓ 创建角色: {role_name}")
            else:
                print(f"  ✓ 角色已存在: {role_name}")
        print("✓ 角色初始化完成")
        
        # 初始化管理员用户
        print("\n初始化管理员用户...")
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            # 获取admin角色
            admin_role = db.query(Role).filter(Role.name == "admin").first()
            if admin_role:
                # 创建管理员用户，默认密码为admin123
                admin_user = User(
                    username="admin",
                    password=User.hash_password("admin123"),
                    email="admin@example.com",
                    name="管理员",
                    role_id=admin_role.id
                )
                db.add(admin_user)
                db.commit()
                print("  ✓ 创建管理员用户: admin")
                print("  ✓ 默认密码: admin123")
        else:
            print("  ✓ 管理员用户已存在")
        print("✓ 管理员用户初始化完成")
        
        print("\n✓ 数据库初始化成功！")
        print("\n接下来你可以：")
        print("1. 运行主程序: python main.py")
        print("2. 访问健康检查: http://localhost:8888/health")
        print("3. 使用默认管理员账户登录: admin / admin123")
        
    except Exception as e:
        print(f"\n✗ 初始化失败: {str(e)}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    main()
