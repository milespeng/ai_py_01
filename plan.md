# 运维系统资源管理模块需求文档

## 1. 项目概述

### 1.1 项目背景
随着企业IT基础设施规模的不断扩大，运维管理的复杂性日益增加。为了提高运维效率，降低管理成本，需要构建一套统一的资源管理系统，实现对服务器、网络设备、存储设备等IT资源的集中管理和监控。

### 1.2 项目目标
- 实现IT资源的全生命周期管理
- 提供资源的可视化查询和统计分析
- 支持资源的自动化部署和配置
- 实现资源的监控和告警
- 提高运维效率，降低管理成本

### 1.3 技术栈
- 开发语言：Python 3.8+
- 数据库：MySQL 8.0+
- Web框架：Tornado
- 前端框架：Vue.js/React
- 监控组件：Prometheus + Grafana
- 输出文件： 历史文件输出到output.md，需求文档来自plan.md,用户手册为user_manual.md

## 2. 功能需求

### 2.1 资源管理

#### 2.1.1 服务器管理
- 服务器基本信息管理（IP、主机名、型号、CPU、内存、磁盘等）
- 服务器状态监控（CPU使用率、内存使用率、磁盘使用率、网络流量等）
- 服务器生命周期管理（新增、修改、删除、退役）
- 服务器分组管理
- 服务器创建者管理（记录创建人信息，在列表中显示创建人）
- 服务器分组创建者管理（记录分组创建人信息）

#### 2.1.2 网络设备管理
- 网络设备基本信息管理（IP、设备类型、厂商、型号等）
- 网络设备状态监控（端口状态、带宽利用率等）
- 网络设备生命周期管理
- 网络设备分组管理

#### 2.1.3 存储设备管理
- 存储设备基本信息管理（存储类型、容量、厂商、型号等）
- 存储设备状态监控（容量使用率、IOPS等）
- 存储设备生命周期管理
- 存储设备分组管理

#### 2.1.4 服务管理
- 服务基本信息管理（名称、描述、状态等）
- 服务与人员的关联管理（服务负责人、运维人员等）
- 服务与资源的关联管理（服务部署的服务器等）
- 服务生命周期管理（新增、修改、删除、启用、禁用）

#### 2.1.5 数据库管理
- 数据库基本信息管理（名称、类型、主机、端口等）
- 数据库类型支持：MySQL、ADB（阿里云数据库）
- 数据库状态管理（活跃、非活跃）
- 数据库生命周期管理（新增、修改、删除、启用、禁用）
- 数据库创建者管理（记录创建人信息，在列表中显示创建人）

#### 2.1.6 中间件管理
- 中间件基本信息管理（名称、类型、主机、端口等）
- 中间件类型支持：Redis、MQ（消息队列）
- 中间件状态管理（活跃、非活跃）
- 中间件生命周期管理（新增、修改、删除、启用、禁用）
- 中间件创建者管理（记录创建人信息，在列表中显示创建人）

#### 2.1.7 域名管理
- 域名基本信息管理（名称、描述等）
- 域名状态管理（活跃、非活跃）
- 域名生命周期管理（新增、修改、删除、启用、禁用）
- 域名创建者管理（记录创建人信息，在列表中显示创建人）

#### 2.1.8 存储管理
- 存储基本信息管理（名称、类型、路径、容量等）
- 存储类型支持：本地存储、网络存储、云存储
- 存储状态管理（活跃、非活跃）
- 存储生命周期管理（新增、修改、删除、启用、禁用）
- 存储创建者管理（记录创建人信息，在列表中显示创建人）

### 2.2 资源监控

#### 2.2.1 监控数据采集
- 支持多协议采集（SNMP、SSH、API等）
- 自定义采集指标和频率
- 采集数据存储和管理

#### 2.2.2 监控告警
- 告警规则配置（阈值、触发条件、告警级别等）
- 告警通知（邮件、短信、企业微信等）
- 告警历史记录和统计

### 2.3 资源报表

#### 2.3.1 资源统计报表
- 资源数量统计（按类型、状态、分组等）
- 资源利用率统计
- 资源趋势分析

#### 2.3.2 自定义报表
- 支持自定义报表模板
- 支持报表导出（Excel、PDF等）

### 2.4 权限管理

#### 2.4.1 用户管理
- 用户基本信息管理
- 用户密码加密存储（使用bcrypt等安全哈希算法）
- 用户角色分配（仅admin角色可操作）
- 用户登录日志
- 用户操作权限控制（仅admin角色可新增、编辑、删除用户）
- 用户创建权限检查（确保只有admin角色可以创建用户）
- 用户列表页面权限控制（根据角色动态显示操作按钮）
- 用户操作的前端交互优化（添加模态框和表单验证）

#### 2.4.2 角色管理
- 角色创建和修改（仅admin角色可操作）
- 角色权限分配（仅admin角色可操作）
- 系统默认角色：
  - admin：拥有所有权限，包括修改用户权限
  - operator：拥有资源管理和监控权限，无权限修改用户权限
  - viewer：仅拥有资源查看权限

#### 2.4.3 权限管理
- 功能权限控制：基于角色的访问控制
- 数据权限控制：不同角色可访问的数据范围不同
- 权限分级：
  - 超级管理员权限：所有操作权限
  - 运维操作权限：资源管理和监控权限
  - 只读查看权限：仅资源查看权限
- 权限审批：敏感操作需要多级审批

### 2.5 审计模块

#### 2.5.1 审计日志记录
- 记录所有资源操作（新增、修改、删除）
- 记录操作人、操作时间、操作类型、操作对象
- 记录变更前后的数据上下文
- 记录操作IP地址和客户端信息
- 支持审计日志的实时记录
- **前端实现**：
  - 自动捕获用户操作事件，包括表单提交、按钮点击等
  - 在前端请求中添加操作上下文信息
  - 支持批量操作的审计日志合并记录
- **后端实现**：
  - 中间件自动捕获所有API请求和响应
  - 数据库触发器记录数据变更
  - 支持异步日志写入，不影响主业务流程

#### 2.5.2 审计日志管理
- 审计日志不可删除，仅支持查询
- 支持按多种条件查询审计日志（操作人、时间范围、操作类型、操作对象等）
- 支持审计日志的导出功能
- 支持审计日志的统计分析
- **前端实现**：
  - 审计日志列表页面，支持分页和排序
  - 高级搜索表单，支持多条件组合查询
  - 日志详情弹窗，显示完整的操作信息
  - 导出功能，支持Excel、CSV格式
  - 统计分析图表，展示操作趋势和分布
- **后端实现**：
  - 审计日志查询API，支持分页和多条件过滤
  - 日志导出API，支持不同格式
  - 统计分析API，提供操作数据的聚合结果
  - 日志数据索引优化，提高查询性能

#### 2.5.3 审计日志安全
- 审计日志数据加密存储
- 访问审计日志需要特殊权限
- 审计日志的完整性保护
- **前端实现**：
  - 权限检查，确保只有授权用户可以访问审计日志
  - 敏感信息脱敏显示
  - 操作日志的访问记录
- **后端实现**：
  - 日志数据加密存储
  - 访问控制中间件
  - 日志完整性验证机制
  - 定期备份审计日志

#### 2.5.4 前后端集成
- **API设计**：
  - GET /api/audit-logs - 获取审计日志列表
  - GET /api/audit-logs/{id} - 获取审计日志详情
  - GET /api/audit-logs/export - 导出审计日志
  - GET /api/audit-logs/stats - 获取审计日志统计
- **数据传输**：
  - 使用JSON格式传输数据
  - 支持分页和数据压缩
  - 包含完整的错误处理
- **前端组件**：
  - 可复用的审计日志查询组件
  - 统一的日志显示模板
  - 响应式设计，支持移动端
- **后端服务**：
  - 独立的审计日志服务
  - 支持水平扩展
  - 高可用性设计

#### 2.5.5 与其他模块集成
- **资源操作审计**：
  - 服务器管理操作的审计
  - 数据库管理操作的审计
  - 中间件管理操作的审计
  - 域名管理操作的审计
  - 存储管理操作的审计
- **用户操作审计**：
  - 用户登录、登出操作的审计
  - 用户权限变更的审计
  - 角色管理操作的审计
- **告警操作审计**：
  - 告警确认、解决操作的审计
  - 告警规则变更的审计
- **集成方式**：
  - 统一的审计日志记录接口
  - 自动注入的审计日志记录器
  - 标准化的审计日志格式

## 3. 非功能需求

### 3.1 性能需求
- 系统响应时间：页面加载时间 < 2秒
- 数据查询时间：复杂查询 < 5秒
- 系统并发数：支持1000+并发用户

### 3.2 可靠性需求
- 系统可用性：99.9%
- 数据备份：每日自动备份
- 故障恢复时间：< 1小时

### 3.3 安全性需求
- 数据传输加密（HTTPS）
- 数据存储加密
- 访问控制和认证
- 密码安全：
  - 使用bcrypt等安全哈希算法存储密码，不可逆
  - 密码长度至少8位，包含大小写字母、数字和特殊字符
  - 定期更换密码，禁止使用弱密码
- 审计日志：所有操作必须记录审计日志，包括操作人、时间、操作类型、变更前后数据
- 审计日志不可删除：通过数据库权限控制和触发器确保审计日志无法被删除
- 审计日志完整性：使用哈希算法或数字签名确保审计日志不被篡改
- 审计日志访问控制：只有授权用户可以访问审计日志
- 审计日志备份：单独备份审计日志，确保数据安全

### 3.4 可扩展性需求
- 支持模块化扩展
- 支持水平扩展
- 支持第三方系统集成

## 4. 技术架构

### 4.1 系统架构图
```
+-------------------+     +-------------------+     +-------------------+
|                   |     |                   |     |                   |
|   前端应用层      |     |   后端服务层      |     |   数据存储层      |
|   (Vue.js/React)  |<--->|   (Tornado)       |<--->|   (MySQL)         |
|                   |     |                   |     |                   |
+-------------------+     +-------------------+     +-------------------+
          ^                         ^                         ^
          |                         |                         |
          v                         v                         v
+-------------------+     +-------------------+     +-------------------+
|                   |     |                   |     |                   |
|   监控组件层      |     |   工具库层        |     |   备份恢复层      |
|   (Prometheus)    |     |   (Paramiko等)    |     |   (mysqldump)     |
|                   |     |                   |     |                   |
+-------------------+     +-------------------+     +-------------------+
```

### 4.2 核心模块

#### 4.2.1 资源管理模块
- 负责资源的CRUD操作
- 资源信息的验证和格式化
- 资源状态的更新和同步

#### 4.2.2 监控模块
- 负责监控数据的采集和处理
- 监控规则的配置和管理
- 告警的生成和发送

#### 4.2.3 报表模块
- 负责报表数据的统计和分析
- 报表模板的管理
- 报表的生成和导出

#### 4.2.4 权限模块
- 负责用户认证和授权
- 角色和权限的管理
- 访问日志的记录

#### 4.2.5 审计模块
- 负责所有操作的审计日志记录
- 变更前后数据的捕获和存储
- 审计日志的查询和统计
- 审计日志的安全保护

## 5. 数据库设计

### 5.1 数据库表结构

#### 5.1.1 服务器表（servers）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 服务器ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：SRV-XXXXX |
| hostname | VARCHAR(255) | NOT NULL UNIQUE | 主机名 |
| ip_address | VARCHAR(50) | NOT NULL UNIQUE | IP地址 |
| os_type | VARCHAR(50) | NOT NULL | 操作系统类型 |
| os_version | VARCHAR(50) | NOT NULL | 操作系统版本 |
| cpu_model | VARCHAR(255) | NOT NULL | CPU型号 |
| cpu_cores | INT | NOT NULL | CPU核心数 |
| memory | INT | NOT NULL | 内存大小（GB） |
| disk_capacity | INT | NOT NULL | 磁盘容量（GB） |
| status | ENUM('active', 'inactive', 'maintenance', 'decommissioned') | NOT NULL | 状态 |
| group_id | INT | FOREIGN KEY | 所属分组ID |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.2 服务器分组表（server_groups）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 分组ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：GRP-XXXXX |
| name | VARCHAR(255) | NOT NULL UNIQUE | 分组名称 |
| description | TEXT | | 分组描述 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.3 监控数据表（monitoring_data）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 数据ID |
| resource_id | INT | NOT NULL | 资源ID |
| resource_type | ENUM('server', 'network', 'storage') | NOT NULL | 资源类型 |
| metric_name | VARCHAR(255) | NOT NULL | 指标名称 |
| metric_value | FLOAT | NOT NULL | 指标值 |
| collected_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 采集时间 |

#### 5.1.4 告警规则表（alert_rules）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 规则ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：RULE-XXXXX |
| name | VARCHAR(255) | NOT NULL | 规则名称 |
| resource_type | ENUM('server', 'network', 'storage') | NOT NULL | 资源类型 |
| metric_name | VARCHAR(255) | NOT NULL | 指标名称 |
| operator | ENUM('>', '<', '>=', '<=', '==', '!=') | NOT NULL | 运算符 |
| threshold | FLOAT | NOT NULL | 阈值 |
| severity | ENUM('info', 'warning', 'critical') | NOT NULL | 告警级别 |
| enabled | BOOLEAN | NOT NULL DEFAULT TRUE | 是否启用 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.5 告警记录表（alerts）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 告警ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：ALERT-XXXXX |
| rule_id | INT | FOREIGN KEY | 规则ID |
| resource_id | INT | NOT NULL | 资源ID |
| resource_type | ENUM('server', 'network', 'storage') | NOT NULL | 资源类型 |
| metric_value | FLOAT | NOT NULL | 指标值 |
| severity | ENUM('info', 'warning', 'critical') | NOT NULL | 告警级别 |
| status | ENUM('triggered', 'acknowledged', 'resolved') | NOT NULL | 告警状态 |
| message | TEXT | NOT NULL | 告警信息 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.6 用户表（users）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 用户ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：USR-XXXXX |
| username | VARCHAR(50) | NOT NULL UNIQUE | 用户名 |
| password | VARCHAR(255) | NOT NULL | 密码（使用bcrypt算法加密存储，不可逆） |
| email | VARCHAR(255) | NOT NULL UNIQUE | 邮箱 |
| name | VARCHAR(255) | NOT NULL | 真实姓名 |
| role_id | INT | FOREIGN KEY | 角色ID |
| status | ENUM('active', 'inactive') | NOT NULL | 状态 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.7 角色表（roles）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 角色ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：ROL-XXXXX |
| name | VARCHAR(50) | NOT NULL UNIQUE | 角色名称 |
| description | TEXT | | 角色描述 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.8 权限表（permissions）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 权限ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：PERM-XXXXX |
| name | VARCHAR(50) | NOT NULL UNIQUE | 权限名称 |
| description | TEXT | | 权限描述 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.9 角色权限关联表（role_permissions）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| role_id | INT | FOREIGN KEY | 角色ID |
| permission_id | INT | FOREIGN KEY | 权限ID |
| PRIMARY KEY | (role_id, permission_id) | | 联合主键 |

#### 5.1.10 审计日志表（audit_logs）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | BIGINT | PRIMARY KEY AUTO_INCREMENT | 日志ID |
| user_id | INT | FOREIGN KEY | 操作人ID |
| username | VARCHAR(50) | NOT NULL | 操作人用户名 |
| action_type | ENUM('create', 'update', 'delete', 'read', 'login', 'logout') | NOT NULL | 操作类型 |
| resource_type | VARCHAR(50) | NOT NULL | 资源类型（server, network_device, storage_device等） |
| resource_id | INT | NOT NULL | 资源ID |
| resource_name | VARCHAR(255) | | 资源名称 |
| old_data | JSON | | 变更前数据 |
| new_data | JSON | | 变更后数据 |
| ip_address | VARCHAR(50) | NOT NULL | 操作IP地址 |
| user_agent | TEXT | | 客户端信息 |
| action_time | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 操作时间 |
| description | TEXT | | 操作描述 |
| INDEX | (user_id, action_time) | | 用户和时间索引 |
| INDEX | (resource_type, resource_id) | | 资源索引 |
| INDEX | (action_type, action_time) | | 操作类型索引 |
| ENGINE | InnoDB | | 使用InnoDB引擎确保事务支持 |
| ROW_FORMAT | COMPRESSED | | 压缩存储以节省空间 |
| COMMENT | '审计日志表，所有操作不可删除' | | 表注释 |

#### 5.1.11 服务表（services）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 服务ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：SVC-XXXXX |
| name | VARCHAR(255) | NOT NULL UNIQUE | 服务名称 |
| description | TEXT | | 服务描述 |
| status | ENUM('active', 'inactive') | NOT NULL DEFAULT 'active' | 状态 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.12 服务用户关联表（service_users）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| service_id | INT | FOREIGN KEY | 服务ID |
| user_instance_id | VARCHAR(255) | FOREIGN KEY | 用户实例ID |
| PRIMARY KEY | (service_id, user_instance_id) | | 联合主键 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |

#### 5.1.13 服务服务器关联表（service_servers）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| service_id | INT | FOREIGN KEY | 服务ID |
| server_instance_id | VARCHAR(255) | FOREIGN KEY | 服务器实例ID |
| PRIMARY KEY | (service_id, server_instance_id) | | 联合主键 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |

#### 5.1.14 数据库表（databases）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 数据库ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：DB-XXXXX |
| name | VARCHAR(255) | NOT NULL UNIQUE | 数据库名称 |
| type | ENUM('mysql', 'adb', 'oracle', 'postgresql', 'mongodb', 'redis') | NOT NULL | 数据库类型 |
| host | VARCHAR(255) | NOT NULL | 主机地址 |
| port | INT | NOT NULL | 端口号 |
| status | ENUM('active', 'inactive') | NOT NULL DEFAULT 'active' | 状态 |
| description | TEXT | | 数据库描述 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.15 中间件表（middleware）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 中间件ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：MID-XXXXX |
| name | VARCHAR(255) | NOT NULL UNIQUE | 中间件名称 |
| type | ENUM('redis', 'mq', 'nginx', 'tomcat', 'apache') | NOT NULL | 中间件类型 |
| host | VARCHAR(255) | NOT NULL | 主机地址 |
| port | INT | NOT NULL | 端口号 |
| status | ENUM('active', 'inactive') | NOT NULL DEFAULT 'active' | 状态 |
| description | TEXT | | 中间件描述 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.16 域名表（domains）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 域名ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：DOM-XXXXX |
| name | VARCHAR(255) | NOT NULL UNIQUE | 域名名称 |
| status | ENUM('active', 'inactive') | NOT NULL DEFAULT 'active' | 状态 |
| description | TEXT | | 域名描述 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.17 存储表（storage）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| id | INT | PRIMARY KEY AUTO_INCREMENT | 存储ID |
| instance_id | VARCHAR(255) | NOT NULL UNIQUE | 实例ID，格式：STR-XXXXX |
| name | VARCHAR(255) | NOT NULL UNIQUE | 存储名称 |
| type | ENUM('local', 'nfs', 'object', 'block') | NOT NULL | 存储类型 |
| path | VARCHAR(255) | NOT NULL | 存储路径 |
| capacity | INT | NOT NULL | 存储容量（GB） |
| status | ENUM('active', 'inactive') | NOT NULL DEFAULT 'active' | 状态 |
| description | TEXT | | 存储描述 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 5.1.18 服务数据库关联表（service_databases）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| service_id | INT | FOREIGN KEY | 服务ID |
| database_instance_id | VARCHAR(255) | FOREIGN KEY | 数据库实例ID |
| PRIMARY KEY | (service_id, database_instance_id) | | 联合主键 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |

#### 5.1.19 服务中间件关联表（service_middleware）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| service_id | INT | FOREIGN KEY | 服务ID |
| middleware_instance_id | VARCHAR(255) | FOREIGN KEY | 中间件实例ID |
| PRIMARY KEY | (service_id, middleware_instance_id) | | 联合主键 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |

#### 5.1.20 服务域名关联表（service_domains）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| service_id | INT | FOREIGN KEY | 服务ID |
| domain_instance_id | VARCHAR(255) | FOREIGN KEY | 域名实例ID |
| PRIMARY KEY | (service_id, domain_instance_id) | | 联合主键 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |

#### 5.1.21 服务存储关联表（service_storage）
| 字段名 | 数据类型 | 约束 | 描述 |
| --- | --- | --- | --- |
| service_id | INT | FOREIGN KEY | 服务ID |
| storage_instance_id | VARCHAR(255) | FOREIGN KEY | 存储实例ID |
| PRIMARY KEY | (service_id, storage_instance_id) | | 联合主键 |
| created_at | DATETIME | NOT NULL DEFAULT CURRENT_TIMESTAMP | 创建时间 |

## 6. 接口设计

### 6.1 RESTful API设计

#### 6.1.1 服务器管理接口
- GET /api/servers - 获取服务器列表
- GET /api/servers/{instance_id} - 获取服务器详情
- POST /api/servers - 新增服务器
- PUT /api/servers/{instance_id} - 修改服务器
- DELETE /api/servers/{instance_id} - 删除服务器
- GET /api/servers/groups - 获取服务器分组列表
- POST /api/servers/groups - 新增服务器分组

#### 6.1.2 监控数据接口
- GET /api/monitoring/{resource_type}/{resource_instance_id} - 获取资源监控数据
- POST /api/monitoring - 上报监控数据

#### 6.1.3 告警管理接口
- GET /api/alerts - 获取告警列表
- GET /api/alerts/{instance_id} - 获取告警详情
- PUT /api/alerts/{instance_id}/acknowledge - 确认告警
- PUT /api/alerts/{instance_id}/resolve - 解决告警
- GET /api/alert-rules - 获取告警规则列表
- POST /api/alert-rules - 新增告警规则
- PUT /api/alert-rules/{instance_id} - 修改告警规则
- DELETE /api/alert-rules/{instance_id} - 删除告警规则

#### 6.1.4 用户权限接口
- POST /api/auth/login - 用户登录
- POST /api/auth/logout - 用户登出
- GET /api/users - 获取用户列表
- POST /api/users - 新增用户
- PUT /api/users/{instance_id} - 修改用户
- DELETE /api/users/{instance_id} - 删除用户
- GET /api/roles - 获取角色列表
- POST /api/roles - 新增角色
- PUT /api/roles/{instance_id} - 修改角色
- DELETE /api/roles/{instance_id} - 删除角色

#### 6.1.5 服务管理接口
- GET /api/services - 获取服务列表
- GET /api/services/{instance_id} - 获取服务详情
- POST /api/services - 新增服务
- PUT /api/services/{instance_id} - 修改服务
- DELETE /api/services/{instance_id} - 删除服务
- PUT /api/services/{instance_id}/status - 更新服务状态
- GET /api/services/{instance_id}/users - 获取服务关联的用户
- POST /api/services/{instance_id}/users - 关联用户到服务
- DELETE /api/services/{instance_id}/users/{user_instance_id} - 取消服务与用户的关联
- GET /api/services/{instance_id}/servers - 获取服务关联的服务器
- POST /api/services/{instance_id}/servers - 关联服务器到服务
- DELETE /api/services/{instance_id}/servers/{server_instance_id} - 取消服务与服务器的关联
- GET /api/services/{instance_id}/databases - 获取服务关联的数据库
- POST /api/services/{instance_id}/databases - 关联数据库到服务
- DELETE /api/services/{instance_id}/databases/{database_instance_id} - 取消服务与数据库的关联
- GET /api/services/{instance_id}/middleware - 获取服务关联的中间件
- POST /api/services/{instance_id}/middleware - 关联中间件到服务
- DELETE /api/services/{instance_id}/middleware/{middleware_instance_id} - 取消服务与中间件的关联
- GET /api/services/{instance_id}/domains - 获取服务关联的域名
- POST /api/services/{instance_id}/domains - 关联域名到服务
- DELETE /api/services/{instance_id}/domains/{domain_instance_id} - 取消服务与域名的关联
- GET /api/services/{instance_id}/storage - 获取服务关联的存储
- POST /api/services/{instance_id}/storage - 关联存储到服务
- DELETE /api/services/{instance_id}/storage/{storage_instance_id} - 取消服务与存储的关联

#### 6.1.6 数据库管理接口
- GET /api/databases - 获取数据库列表
- GET /api/databases/{instance_id} - 获取数据库详情
- POST /api/databases - 新增数据库
- PUT /api/databases/{instance_id} - 修改数据库
- DELETE /api/databases/{instance_id} - 删除数据库
- PUT /api/databases/{instance_id}/status - 更新数据库状态

#### 6.1.7 中间件管理接口
- GET /api/middleware - 获取中间件列表
- GET /api/middleware/{instance_id} - 获取中间件详情
- POST /api/middleware - 新增中间件
- PUT /api/middleware/{instance_id} - 修改中间件
- DELETE /api/middleware/{instance_id} - 删除中间件
- PUT /api/middleware/{instance_id}/status - 更新中间件状态

#### 6.1.8 域名管理接口
- GET /api/domains - 获取域名列表
- GET /api/domains/{instance_id} - 获取域名详情
- POST /api/domains - 新增域名
- PUT /api/domains/{instance_id} - 修改域名
- DELETE /api/domains/{instance_id} - 删除域名
- PUT /api/domains/{instance_id}/status - 更新域名状态

#### 6.1.9 存储管理接口
- GET /api/storage - 获取存储列表
- GET /api/storage/{instance_id} - 获取存储详情
- POST /api/storage - 新增存储
- PUT /api/storage/{instance_id} - 修改存储
- DELETE /api/storage/{instance_id} - 删除存储
- PUT /api/storage/{instance_id}/status - 更新存储状态

#### 6.1.10 审计日志接口
- GET /api/audit-logs - 获取审计日志列表（支持分页、筛选）
- GET /api/audit-logs/{id} - 获取审计日志详情
- GET /api/audit-logs/export - 导出审计日志
- GET /api/audit-logs/stats - 获取审计日志统计分析

## 7. 部署方案

### 7.1 硬件部署
- 应用服务器：2台（主备）
- 数据库服务器：2台（主从复制）
- 监控服务器：1台

### 7.2 软件部署
- 操作系统：CentOS 7.9
- Web服务器：Nginx
- 应用服务器：uWSGI/Gunicorn
- 数据库：MySQL 8.0
- 监控组件：Prometheus + Grafana

### 7.3 部署架构
```
+-------------------+     +-------------------+     +-------------------+
|                   |     |                   |     |                   |
|   Nginx负载均衡   |<--->|   应用服务器集群  |<--->|   MySQL主从集群   |
|                   |     |                   |     |                   |
+-------------------+     +-------------------+     +-------------------+
          ^                         ^                         ^
          |                         |                         |
          v                         v                         v
+-------------------+     +-------------------+     +-------------------+
|                   |     |                   |     |                   |
|   Prometheus监控  |<--->|   Grafana可视化   |<--->|   告警通知服务    |
|                   |     |                   |     |                   |
+-------------------+     +-------------------+     +-------------------+
```

## 8. 测试计划

### 8.1 测试策略
- 单元测试：覆盖核心功能模块
- 集成测试：测试模块间的交互
- 系统测试：测试整个系统的功能和性能
- 压力测试：测试系统在高并发下的表现
- 安全测试：测试系统的安全性

### 8.2 测试工具
- 单元测试：pytest
- 集成测试：pytest + requests
- 压力测试：JMeter
- 安全测试：OWASP ZAP

### 8.3 测试用例
- 服务器CRUD操作测试
- 监控数据采集和上报测试
- 告警规则配置和触发测试
- 用户登录和权限测试
- 系统性能测试

## 9. 项目进度

| 阶段 | 时间 | 任务 |
| --- | --- | --- |
| 需求分析 | 第1周 | 需求调研和分析，编写需求文档 |
| 设计阶段 | 第2周 | 系统架构设计，数据库设计，接口设计 |
| 开发阶段 | 第3-6周 | 核心功能开发，包括资源管理、监控模块、告警模块、权限模块 |
| 测试阶段 | 第7周 | 单元测试、集成测试、系统测试、压力测试、安全测试 |
| 部署阶段 | 第8周 | 系统部署、配置、上线 |
| 运维阶段 | 持续 | 系统维护、bug修复、功能迭代 |

## 10. 风险评估

### 10.1 技术风险
- 监控数据量过大，可能导致性能问题
- 系统集成复杂度高，可能出现兼容性问题
- 安全漏洞，可能导致数据泄露

### 10.2 管理风险
- 需求变更频繁，可能导致项目延期
- 人员变动，可能影响项目进度

### 10.3 应对措施
- 采用分布式架构，支持水平扩展
- 建立完善的测试体系，确保系统质量
- 加强安全意识培训，定期进行安全审计
- 建立变更管理流程，严格控制需求变更
- 加强团队建设，提高团队凝聚力和稳定性

## 11. 结论

本需求文档详细描述了运维系统资源管理模块的功能需求、非功能需求、技术架构、数据库设计、接口设计、部署方案、测试计划和项目进度。该模块将实现IT资源的全生命周期管理，提供资源的可视化查询和统计分析，支持资源的自动化部署和配置，实现资源的监控和告警，提高运维效率，降低管理成本。

通过本项目的实施，将有助于企业建立统一的资源管理平台，提高IT基础设施的管理水平和运维效率，为企业的业务发展提供有力的支撑。