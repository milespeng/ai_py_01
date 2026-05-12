# 运维系统资源管理模块

## 项目概述

运维系统资源管理模块是一个基于Python和Tornado框架开发的IT资源管理系统，用于实现对服务器、网络设备、存储设备等IT资源的集中管理和监控。

### 功能特性

- 🔹 **资源管理**：服务器、网络设备、存储设备的全生命周期管理
- 🔹 **资源监控**：实时监控资源状态，支持多协议采集
- 🔹 **告警管理**：基于规则的告警生成、确认和解决流程
- 🔹 **权限管理**：基于角色的访问控制，支持细粒度权限分配
- 🔹 **审计日志**：记录所有操作，支持查询和统计分析
- 🔹 **报表统计**：资源使用情况统计和趋势分析

## 技术栈

- **开发语言**：Python 3.8+
- **Web框架**：Tornado 6.4+
- **数据库**：MySQL 8.0+
- **ORM框架**：SQLAlchemy 2.0+
- **密码加密**：bcrypt
- **认证机制**：JWT
- **配置管理**：YAML

## 目录结构

```
ai_py_01/
├── model/               # 数据模型层
│   ├── server.py        # 服务器模型
│   ├── monitoring.py    # 监控数据模型
│   ├── alert.py         # 告警模型
│   ├── user.py          # 用户和权限模型
│   └── audit.py         # 审计日志模型
├── controller/          # 控制器层
├── view/                # 视图层
├── utils/               # 工具模块
│   ├── db.py            # 数据库连接
│   ├── auth.py          # 认证和权限
│   ├── audit.py         # 审计日志
│   └── alert.py         # 告警管理
├── config.py            # 配置文件
├── alert_rules.yaml     # 告警规则配置
├── requirements.txt     # 依赖列表
├── main.py              # 主程序入口
├── scripts/             # 脚本目录
│   └── init_db.py       # 数据库初始化脚本
├── logs/                # 日志目录
└── README.md            # 项目说明文档
```

## 安装步骤

### 1. 克隆项目

```bash
git clone <项目地址>
cd ai_py_01
```

### 2. 安装依赖

```bash
# 安装系统依赖
sudo apt update
sudo apt install -y python3-pip mysql-client-core-8.0

# 安装Python依赖
pip3 install -r requirements.txt
```

### 3. 配置数据库

创建MySQL数据库：

```bash
mysql -u root -p
CREATE DATABASE ops_resource_manager CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. 配置文件

编辑 `config.py` 文件，修改数据库连接信息：

```python
# 数据库配置
DATABASE_HOST = 'localhost'
DATABASE_PORT = 3306
DATABASE_USER = 'root'
DATABASE_PASSWORD = 'your_password'
DATABASE_NAME = 'ops_resource_manager'
```

## 初始化数据库

运行数据库初始化脚本，创建表结构、默认角色、权限和管理员用户：

```bash
python3 scripts/init_db.py
```

初始化完成后，会创建以下默认角色：
- `admin`：拥有所有权限
- `operator`：拥有资源管理和监控权限
- `viewer`：仅拥有查看权限

默认管理员账号：
- 用户名：`admin`
- 密码：`admin123`

## 运行项目

### 启动Web服务器

```bash
python3 main.py
```

### 命令行参数

```bash
# 查看帮助
python3 main.py --help

# 指定端口和地址
python3 main.py --port=8888 --host=0.0.0.0

# 调试模式
python3 main.py --debug=True

# 初始化数据库
python3 main.py --initdb=True

# 初始化告警规则
python3 main.py --initalert=True
```

## 访问系统

- 健康检查：http://localhost:8888/health
- API文档：http://localhost:8888/api/docs

## API接口

### 服务器管理

| 方法 | 路径 | 描述 | 权限 |
|------|------|------|------|
| GET | /api/servers | 获取服务器列表 | server_view |
| GET | /api/servers/{id} | 获取服务器详情 | server_view |
| POST | /api/servers | 新增服务器 | server_create |
| PUT | /api/servers/{id} | 修改服务器 | server_edit |
| DELETE | /api/servers/{id} | 删除服务器 | server_delete |

### 告警管理

| 方法 | 路径 | 描述 | 权限 |
|------|------|------|------|
| GET | /api/alerts | 获取告警列表 | alert_view |
| GET | /api/alerts/{id} | 获取告警详情 | alert_view |
| PUT | /api/alerts/{id}/acknowledge | 确认告警 | alert_acknowledge |
| PUT | /api/alerts/{id}/resolve | 解决告警 | alert_resolve |

### 用户管理

| 方法 | 路径 | 描述 | 权限 |
|------|------|------|------|
| GET | /api/users | 获取用户列表 | user_view |
| POST | /api/users | 新增用户 | user_create |
| PUT | /api/users/{id} | 修改用户 | user_edit |
| DELETE | /api/users/{id} | 删除用户 | user_delete |

## 开发说明

### 代码风格

- 使用 `black` 进行代码格式化
- 使用 `flake8` 进行代码检查
- 使用 `mypy` 进行类型检查

```bash
# 代码格式化
black .

# 代码检查
flake8 .

# 类型检查
mypy .
```

### 测试

```bash
# 运行单元测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=.
```

## 配置说明

### 告警规则配置

编辑 `alert_rules.yaml` 文件，配置告警规则：

```yaml
alert_rules:
  - id: 1
    name: CPU使用率过高告警
    resource_type: server
    metric_name: cpu_usage
    operator: '>'
    threshold: 80
    severity: warning
    enabled: true
    description: 当服务器CPU使用率超过80%时触发警告
    notification_channels: [email, wechat]
```

### 环境变量

支持通过环境变量覆盖配置：

- `SECRET_KEY`：用于签名JWT令牌
- `DB_HOST`：数据库主机
- `DB_PORT`：数据库端口
- `DB_USER`：数据库用户名
- `DB_PASSWORD`：数据库密码
- `DB_NAME`：数据库名称

## 部署方案

### 生产环境部署

1. 使用Nginx作为反向代理
2. 使用systemd管理服务
3. 配置SSL证书
4. 启用日志旋转

### Docker部署

（待实现）

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请联系：
- 邮箱：admin@example.com
- 项目地址：<项目GitHub地址>
