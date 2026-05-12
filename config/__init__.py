# 配置模块初始化文件
# 导出所有配置类和函数

from .config import Config, get_config

__all__ = ['Config', 'get_config']