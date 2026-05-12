# 运维系统资源管理模块配置文件
# 所有配置项集中管理，便于维护和部署

import os
from datetime import timedelta

class Config:
    """系统配置类"""
    
    # 基础配置
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-here')
    
    # Tornado服务器配置
    TORNADO_HOST = '0.0.0.0'
    TORNADO_PORT = 8888
    TORNADO_DEBUG = False
    TORNADO_LOG_LEVEL = 'info'
    TORNADO_MAX_WORKERS = 4
    
    # 数据库配置
    DATABASE_HOST = os.environ.get('DB_HOST', 'localhost')
    DATABASE_PORT = int(os.environ.get('DB_PORT', 3306))
    DATABASE_USER = os.environ.get('DB_USER', 'root')
    DATABASE_PASSWORD = os.environ.get('DB_PASSWORD', '1234')
    DATABASE_NAME = os.environ.get('DB_NAME', 'ops_resource_manager')
    DATABASE_CHARSET = 'utf8mb4'
    DATABASE_POOL_SIZE = 10
    DATABASE_MAX_OVERFLOW = 20
    
    # 成本配置
    COST_CONFIG = {
        # 服务器成本配置
        'server': {
            'cpu_cost_per_core_per_hour': 0.05,  # 每核CPU每小时成本
            'memory_cost_per_gb_per_hour': 0.02,  # 每GB内存每小时成本
            'disk_cost_per_gb_per_hour': 0.001,  # 每GB磁盘每小时成本
        },
        # 网络设备成本配置
        'network_device': {
            'port_cost_per_port_per_month': 100,  # 每个端口每月成本
            'bandwidth_cost_per_mbps_per_month': 50,  # 每Mbps带宽每月成本
        },
        # 存储设备成本配置
        'storage_device': {
            'ssd_cost_per_gb_per_month': 0.1,  # 每GB SSD存储每月成本
            'hdd_cost_per_gb_per_month': 0.03,  # 每GB HDD存储每月成本
        },
        # 计费周期配置
        'billing_cycle': {
            'server': 'hourly',  # 服务器按小时计费
            'network_device': 'monthly',  # 网络设备按月计费
            'storage_device': 'monthly',  # 存储设备按月计费
        },
        # 折旧规则配置
        'depreciation': {
            'server_lifetime_months': 36,  # 服务器生命周期36个月
            'network_device_lifetime_months': 60,  # 网络设备生命周期60个月
            'storage_device_lifetime_months': 48,  # 存储设备生命周期48个月
        }
    }
    
    # 监控配置
    MONITORING_CONFIG = {
        'collect_interval': 60,  # 监控数据采集间隔（秒）
        'metrics_retention_days': 30,  # 监控数据保留天数
        'prometheus_url': 'http://localhost:9090',
        'grafana_url': 'http://localhost:3000',
    }
    
    # 告警配置
    ALERT_CONFIG = {
        'alert_rules_file': 'config/alert_rules.yaml',  # 告警规则文件路径
        'alert_notification_channels': ['email', 'wechat'],
        'email_config': {
            'smtp_server': 'smtp.example.com',
            'smtp_port': 587,
            'smtp_user': 'alert@example.com',
            'smtp_password': 'password',
            'smtp_tls': True,
        },
        'wechat_config': {
            'corp_id': 'your-corp-id',
            'agent_id': 'your-agent-id',
            'secret': 'your-secret',
        },
    }
    
    # 审计配置
    AUDIT_CONFIG = {
        'log_retention_days': 180,  # 审计日志保留天数
        'log_rotation': 'daily',  # 审计日志轮转策略
        'log_compression': True,  # 审计日志压缩
        'encrypt_logs': True,  # 审计日志加密存储
    }
    
    # 日志配置
    LOG_CONFIG = {
        'log_level': 'INFO',
        'log_file': '/var/log/ops_resource_manager.log',
        'log_max_bytes': 100 * 1024 * 1024,  # 100MB
        'log_backup_count': 5,
    }
    
    # 权限配置
    PERMISSION_CONFIG = {
        'token_expire_hours': 24,  # Token过期时间
        'password_min_length': 8,  # 密码最小长度
        'password_complexity': True,  # 密码复杂度要求
    }
    
    # API配置
    API_CONFIG = {
        'rate_limit_per_minute': 100,  # 每分钟API请求限制
        'max_page_size': 100,  # 分页最大每页数量
    }
    
    # 备份配置
    BACKUP_CONFIG = {
        'backup_path': '/data/backups',
        'backup_interval_hours': 24,  # 备份间隔
        'backup_retention_days': 7,  # 备份保留天数
        'auto_backup': True,  # 自动备份开关
    }

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    TORNADO_DEBUG = True
    TORNADO_LOG_LEVEL = 'debug'
    DATABASE_NAME = 'ops_resource_manager_dev'
    LOG_CONFIG = {
        'log_level': 'DEBUG',
        'log_file': 'dev.log',
        'log_max_bytes': 10 * 1024 * 1024,  # 10MB
        'log_backup_count': 3,
    }

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DEBUG = True
    TORNADO_DEBUG = True
    DATABASE_NAME = 'ops_resource_manager_test'
    DATABASE_POOL_SIZE = 5
    LOG_CONFIG = {
        'log_level': 'DEBUG',
        'log_file': 'test.log',
        'log_max_bytes': 5 * 1024 * 1024,  # 5MB
        'log_backup_count': 2,
    }

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    TORNADO_DEBUG = False
    TORNADO_LOG_LEVEL = 'warning'
    DATABASE_POOL_SIZE = 20
    DATABASE_MAX_OVERFLOW = 40
    LOG_CONFIG = {
        'log_level': 'WARNING',
        'log_file': '/var/log/ops_resource_manager/ops_resource_manager.log',
        'log_max_bytes': 200 * 1024 * 1024,  # 200MB
        'log_backup_count': 10,
    }

# 配置映射
config_map = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}

# 获取配置实例
def get_config(config_name=None):
    """获取配置实例"""
    if config_name is None:
        config_name = os.environ.get('CONFIG_ENV', 'development')
    return config_map.get(config_name, config_map['default'])()
