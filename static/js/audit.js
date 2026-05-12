// 导入工具函数
import { getCurrentUser, logout, fetchWithAuth } from '/static/js/login_new.js';

document.addEventListener('DOMContentLoaded', function() {
    // 全局变量
    let currentPage = 1;
    const pageSize = 10;
    
    // 初始化页面
    initPage();
    
    // 初始化函数
    function initPage() {
        // 检查是否已登录
        const user = getCurrentUser();
        if (!user) {
            window.location.href = '/login';
            return;
        }
        
        // 设置用户名
        const usernameElement = document.getElementById('username');
        if (usernameElement) {
            usernameElement.textContent = user.name;
        }
        
        // 绑定退出登录事件
        const logoutBtnElement = document.getElementById('logout-btn');
        if (logoutBtnElement) {
            logoutBtnElement.addEventListener('click', logout);
        }
        
        // 绑定事件
        bindEvents();
        // 加载日志列表
        loadAuditLogs();
        // 初始化侧边栏折叠功能
        initSidebar();
    }
    
    // 绑定事件
    function bindEvents() {
        // 搜索表单提交
        document.getElementById('search-form').addEventListener('submit', function(e) {
            e.preventDefault();
            currentPage = 1;
            loadAuditLogs();
        });
        
        // 导出按钮点击
        document.getElementById('export-btn').addEventListener('click', exportAuditLogs);
        
        // 统计分析按钮点击
        document.getElementById('stats-btn').addEventListener('click', showStats);
        
        // 模态框关闭
        document.querySelectorAll('.modal .close, .modal .close-btn').forEach(function(btn) {
            btn.addEventListener('click', function() {
                this.closest('.modal').style.display = 'none';
            });
        });
        
        // 点击模态框外部关闭
        window.addEventListener('click', function(e) {
            if (e.target.classList.contains('modal')) {
                e.target.style.display = 'none';
            }
        });
    }
    
    // 加载审计日志
    function loadAuditLogs() {
        // 检查是否已登录
        if (!getCurrentUser()) {
            return;
        }
        
        // 收集搜索参数
        const params = new URLSearchParams();
        params.append('page', currentPage);
        params.append('page_size', pageSize);
        
        // 操作人
        const user = document.getElementById('user').value;
        if (user) params.append('user', user);
        
        // 操作类型
        const actionType = document.getElementById('action-type').value;
        if (actionType) params.append('action_type', actionType);
        
        // 资源类型
        const resourceType = document.getElementById('resource-type').value;
        if (resourceType) params.append('resource_type', resourceType);
        
        // 开始时间
        const startTime = document.getElementById('start-time').value;
        if (startTime) params.append('start_time', startTime);
        
        // 结束时间
        const endTime = document.getElementById('end-time').value;
        if (endTime) params.append('end_time', endTime);
        
        // 操作IP
        const ip = document.getElementById('ip').value;
        if (ip) params.append('ip', ip);
        
        // 发送请求
        fetchWithAuth(`/api/audit-logs?${params.toString()}`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    renderAuditLogs(data.data.items);
                    renderPagination(data.data.total, currentPage, pageSize);
                } else {
                    alert('加载日志失败: ' + data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                // 避免在未登录时重复弹出提示
                if (error.message !== '未登录' && error.message !== '认证失败') {
                    alert('加载日志失败，请稍后重试');
                }
            });
    }
    
    // 渲染审计日志列表
    function renderAuditLogs(logs) {
        const tbody = document.querySelector('#audit-table tbody');
        tbody.innerHTML = '';
        
        if (logs.length === 0) {
            const row = document.createElement('tr');
            row.innerHTML = '<td colspan="8" class="no-data">暂无审计日志数据</td>';
            tbody.appendChild(row);
            return;
        }
        
        logs.forEach(log => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${log.action_time}</td>
                <td>${log.username}</td>
                <td>${getActionTypeText(log.action_type)}</td>
                <td>${log.resource_type}</td>
                <td>${log.resource_name || '-'}</td>
                <td>${log.ip_address}</td>
                <td>${log.description || '-'}</td>
                <td>
                    <button class="btn btn-sm btn-primary view-btn" data-id="${log.id}">查看</button>
                </td>
            `;
            tbody.appendChild(row);
        });
        
        // 绑定查看按钮事件
        document.querySelectorAll('.view-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const logId = this.getAttribute('data-id');
                viewLogDetail(logId);
            });
        });
    }
    
    // 渲染分页控件
    function renderPagination(total, current, pageSize) {
        const pagination = document.getElementById('pagination');
        const totalPages = Math.ceil(total / pageSize);
        
        let html = `
            <div class="pagination-info">
                共 ${total} 条记录，第 ${current} / ${totalPages} 页
            </div>
            <div class="pagination-buttons">
        `;
        
        // 上一页
        if (current > 1) {
            html += `<button class="btn btn-sm" data-page="${current - 1}">上一页</button>`;
        }
        
        // 页码
        const startPage = Math.max(1, current - 2);
        const endPage = Math.min(totalPages, startPage + 4);
        
        for (let i = startPage; i <= endPage; i++) {
            html += `<button class="btn btn-sm ${i === current ? 'active' : ''}" data-page="${i}">${i}</button>`;
        }
        
        // 下一页
        if (current < totalPages) {
            html += `<button class="btn btn-sm" data-page="${current + 1}">下一页</button>`;
        }
        
        html += `</div>`;
        pagination.innerHTML = html;
        
        // 绑定分页按钮事件
        document.querySelectorAll('#pagination button[data-page]').forEach(btn => {
            btn.addEventListener('click', function() {
                currentPage = parseInt(this.getAttribute('data-page'));
                loadAuditLogs();
            });
        });
    }
    
    // 查看日志详情
    function viewLogDetail(logId) {
        // 检查是否已登录
        if (!getCurrentUser()) {
            return;
        }
        
        fetchWithAuth(`/api/audit-logs/${logId}`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const log = data.data;
                    const detailContent = document.getElementById('detail-content');
                    
                    let html = `
                        <div class="detail-item">
                            <label>操作时间:</label>
                            <span>${log.action_time}</span>
                        </div>
                        <div class="detail-item">
                            <label>操作人:</label>
                            <span>${log.username}</span>
                        </div>
                        <div class="detail-item">
                            <label>操作类型:</label>
                            <span>${getActionTypeText(log.action_type)}</span>
                        </div>
                        <div class="detail-item">
                            <label>资源类型:</label>
                            <span>${log.resource_type}</span>
                        </div>
                        <div class="detail-item">
                            <label>资源ID:</label>
                            <span>${log.resource_id}</span>
                        </div>
                        <div class="detail-item">
                            <label>资源名称:</label>
                            <span>${log.resource_name || '-'}</span>
                        </div>
                        <div class="detail-item">
                            <label>操作IP:</label>
                            <span>${log.ip_address}</span>
                        </div>
                        <div class="detail-item">
                            <label>客户端信息:</label>
                            <span>${log.user_agent || '-'}</span>
                        </div>
                        <div class="detail-item">
                            <label>操作描述:</label>
                            <span>${log.description || '-'}</span>
                        </div>
                    `;
                    
                    // 变更前数据
                    if (log.old_data) {
                        html += `
                            <div class="detail-section">
                                <h3>变更前数据:</h3>
                                <pre>${JSON.stringify(log.old_data, null, 2)}</pre>
                            </div>
                        `;
                    }
                    
                    // 变更后数据
                    if (log.new_data) {
                        html += `
                            <div class="detail-section">
                                <h3>变更后数据:</h3>
                                <pre>${JSON.stringify(log.new_data, null, 2)}</pre>
                            </div>
                        `;
                    }
                    
                    detailContent.innerHTML = html;
                    document.getElementById('detail-modal').style.display = 'block';
                } else {
                    alert('获取日志详情失败: ' + data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                // 避免在未登录时重复弹出提示
                if (error.message !== '未登录' && error.message !== '认证失败') {
                    alert('获取日志详情失败，请稍后重试');
                }
            });
    }
    
    // 导出审计日志
    function exportAuditLogs() {
        // 检查是否已登录
        if (!getCurrentUser()) {
            return;
        }
        
        // 收集搜索参数
        const params = new URLSearchParams();
        
        // 操作人
        const user = document.getElementById('user').value;
        if (user) params.append('user', user);
        
        // 操作类型
        const actionType = document.getElementById('action-type').value;
        if (actionType) params.append('action_type', actionType);
        
        // 资源类型
        const resourceType = document.getElementById('resource-type').value;
        if (resourceType) params.append('resource_type', resourceType);
        
        // 开始时间
        const startTime = document.getElementById('start-time').value;
        if (startTime) params.append('start_time', startTime);
        
        // 结束时间
        const endTime = document.getElementById('end-time').value;
        if (endTime) params.append('end_time', endTime);
        
        // 操作IP
        const ip = document.getElementById('ip').value;
        if (ip) params.append('ip', ip);
        
        // 下载文件
        fetchWithAuth(`/api/audit-logs/export?${params.toString()}`)
            .then(response => {
                // 获取文件名
                const contentDisposition = response.headers.get('content-disposition');
                let filename = 'audit_logs.csv';
                if (contentDisposition) {
                    const match = contentDisposition.match(/filename="([^"]+)"/);
                    if (match) {
                        filename = match[1];
                    }
                }
                
                // 转换为Blob并下载
                return response.blob().then(blob => {
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = filename;
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    window.URL.revokeObjectURL(url);
                });
            })
            .catch(error => {
                console.error('Error:', error);
                // 避免在未登录时重复弹出提示
                if (error.message !== '未登录' && error.message !== '认证失败') {
                    alert('导出日志失败，请稍后重试');
                }
            });
    }
    
    // 显示统计分析
    function showStats() {
        // 检查是否已登录
        if (!getCurrentUser()) {
            return;
        }
        
        fetchWithAuth('/api/audit-logs/stats')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const statsContent = document.getElementById('stats-content');
                    const stats = data.data;
                    
                    let html = `
                        <div class="stats-section">
                            <h3>操作类型统计</h3>
                            <div class="stats-grid">
                                ${Object.entries(stats.action_type_stats).map(([type, count]) => `
                                    <div class="stats-item">
                                        <label>${getActionTypeText(type)}:</label>
                                        <span>${count}</span>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                        <div class="stats-section">
                            <h3>资源类型统计</h3>
                            <div class="stats-grid">
                                ${Object.entries(stats.resource_type_stats).map(([type, count]) => `
                                    <div class="stats-item">
                                        <label>${type}:</label>
                                        <span>${count}</span>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                        <div class="stats-section">
                            <h3>最近操作趋势</h3>
                            <div class="trend-chart">
                                ${stats.recent_trend.map(item => `
                                    <div class="trend-item">
                                        <label>${item.date}:</label>
                                        <div class="trend-bar">
                                            <div class="trend-fill" style="width: ${(item.count / Math.max(...stats.recent_trend.map(t => t.count))) * 100}%"></div>
                                        </div>
                                        <span>${item.count}</span>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    `;
                    
                    statsContent.innerHTML = html;
                    document.getElementById('stats-modal').style.display = 'block';
                } else {
                    alert('获取统计数据失败: ' + data.message);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                // 避免在未登录时重复弹出提示
                if (error.message !== '未登录' && error.message !== '认证失败') {
                    alert('获取统计数据失败，请稍后重试');
                }
            });
    }
    
    // 获取操作类型文本
    function getActionTypeText(actionType) {
        const actionTypes = {
            'create': '创建',
            'update': '更新',
            'delete': '删除',
            'read': '读取',
            'login': '登录',
            'logout': '登出'
        };
        return actionTypes[actionType] || actionType;
    }
    
    // 初始化侧边栏折叠功能
    function initSidebar() {
        const submenuToggles = document.querySelectorAll('.has-submenu > a');
        
        submenuToggles.forEach(toggle => {
            toggle.addEventListener('click', function(e) {
                e.preventDefault();
                const parent = this.parentElement;
                const submenu = parent.querySelector('.submenu');
                
                // 切换当前子菜单的显示/隐藏
                parent.classList.toggle('active');
                submenu.style.display = submenu.style.display === 'block' ? 'none' : 'block';
                
                // 关闭其他子菜单
                document.querySelectorAll('.has-submenu').forEach(item => {
                    if (item !== parent) {
                        item.classList.remove('active');
                        const otherSubmenu = item.querySelector('.submenu');
                        if (otherSubmenu) {
                            otherSubmenu.style.display = 'none';
                        }
                    }
                });
            });
        });
    }
});