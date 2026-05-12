# 变更记录

## [未发布]

### 修复

- 修复新增服务器按钮失败的问题
- 修复控制台错误 `TypeError: Cannot read properties of null (reading 'addEventListener')`
- 修复控制台错误 `加载数据失败: SyntaxError: Unexpected token 'T', "Traceback "... is not valid JSON`
- 修复服务器控制器的属性错误，将 `self.path` 改为 `self.request.path`
- 添加服务器分组路由 `/api/servers/groups`
- 完善服务器控制器的错误处理，确保所有异常都返回JSON格式响应
- 修复前端代码的重复问题，删除HTML文件中的内联JavaScript代码
- 修改server.js文件使用ES模块语法
- 更新所有函数使用fetchWithAuth进行认证请求
- 修复事件监听器的绑定问题
- 优化前端功能实现，确保分页、搜索、筛选等功能正常工作
- 完善新增服务器、编辑服务器、查看服务器详情等功能

## [初始版本]

### 功能

- 服务器管理模块
- 用户认证模块
- 告警管理模块
- 告警规则模块
- 用户管理模块
- 审计日志模块