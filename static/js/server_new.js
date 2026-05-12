// 服务器管理页面脚本

// 导入工具函数
import { getCurrentUser, logout, fetchWithAuth } from './login_new.js';

// 当前页码和每页数量
let currentPage = 1;
const pageSize = 10;
// 服务器分组列表
let serverGroups = [];

// 初始化页面
export function initPage() {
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
    
    // 绑定事件
    bindEvents();
    
    // 加载服务器列表
    loadServers();
    
    // 加载服务器分组
    loadServerGroups();
    
    // 初始化侧边栏折叠功能
    initSidebar();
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

// 绑定事件
export function bindEvents() {
    // 退出登录按钮
    const logoutBtnElement = document.getElementById('logout-btn');
    if (logoutBtnElement) {
        logoutBtnElement.addEventListener('click', logout);
    }
    
    // 新增服务器按钮
    const addServerBtnElement = document.getElementById('add-server-btn');
    if (addServerBtnElement) {
        addServerBtnElement.addEventListener('click', openAddServerModal);
    }
    
    // 关闭新增服务器模态框
    const closeAddModalElement = document.getElementById('close-add-modal');
    if (closeAddModalElement) {
        closeAddModalElement.addEventListener('click', closeAddServerModal);
    }
    
    const cancelAddServerElement = document.getElementById('cancel-add-server');
    if (cancelAddServerElement) {
        cancelAddServerElement.addEventListener('click', closeAddServerModal);
    }
    
    // 新增服务器表单提交
    const addServerFormElement = document.getElementById('add-server-form');
    if (addServerFormElement) {
        addServerFormElement.addEventListener('submit', submitAddServerForm);
    }
    
    // 搜索按钮
    const searchBtnElement = document.getElementById('search-btn');
    if (searchBtnElement) {
        searchBtnElement.addEventListener('click', searchServers);
    }
    
    // 搜索输入框回车键
    const searchInputElement = document.getElementById('search-input');
    if (searchInputElement) {
        searchInputElement.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchServers();
            }
        });
    }
    
    // 分组筛选
    const groupFilterElement = document.getElementById('group-filter');
    if (groupFilterElement) {
        groupFilterElement.addEventListener('change', filterServers);
    }
    
    // 状态筛选
    const statusFilterElement = document.getElementById('status-filter');
    if (statusFilterElement) {
        statusFilterElement.addEventListener('change', filterServers);
    }
    
    // 分页按钮
    const prevPageElement = document.getElementById('prev-page');
    if (prevPageElement) {
        prevPageElement.addEventListener('click', prevPage);
    }
    
    const nextPageElement = document.getElementById('next-page');
    if (nextPageElement) {
        nextPageElement.addEventListener('click', nextPage);
    }
    
    // 编辑服务器模态框事件
    const closeEditModalElement = document.getElementById('close-edit-modal');
    if (closeEditModalElement) {
        closeEditModalElement.addEventListener('click', closeEditServerModal);
    }
    
    const cancelEditServerElement = document.getElementById('cancel-edit-server');
    if (cancelEditServerElement) {
        cancelEditServerElement.addEventListener('click', closeEditServerModal);
    }
    
    // 服务器详情模态框事件
    const closeDetailModalElement = document.getElementById('close-detail-modal');
    if (closeDetailModalElement) {
        closeDetailModalElement.addEventListener('click', closeDetailServerModal);
    }
    
    const closeDetailServerElement = document.getElementById('close-detail-server');
    if (closeDetailServerElement) {
        closeDetailServerElement.addEventListener('click', closeDetailServerModal);
    }
}

// 退出登录函数已从login.js导入

// 打开新增服务器模态框
export function openAddServerModal() {
    // 清空表单
    const addServerFormElement = document.getElementById('add-server-form');
    if (addServerFormElement) {
        addServerFormElement.reset();
    }
    
    const addFormErrorElement = document.getElementById('add-form-error');
    if (addFormErrorElement) {
        addFormErrorElement.textContent = '';
    }
    
    // 显示模态框
    const addServerModalElement = document.getElementById('add-server-modal');
    if (addServerModalElement) {
        addServerModalElement.style.display = 'block';
    }
}

// 关闭新增服务器模态框
export function closeAddServerModal() {
    document.getElementById('add-server-modal').style.display = 'none';
}

// 新增服务器表单提交
async function submitAddServerForm(e) {
    e.preventDefault();
    
    try {
        // 获取表单数据
        const form = document.getElementById('add-server-form');
        const formData = new FormData(form);
        
        // 转换为JSON
        const data = {
            hostname: formData.get('hostname'),
            ip_address: formData.get('ip_address'),
            os_type: formData.get('os_type'),
            os_version: formData.get('os_version'),
            cpu_model: formData.get('cpu_model'),
            cpu_cores: parseInt(formData.get('cpu_cores')),
            memory: parseInt(formData.get('memory')),
            disk_capacity: parseInt(formData.get('disk_capacity')),
            status: formData.get('status'),
            group_id: formData.get('group_id') || null
        };
        
        // 发送请求
        const response = await fetchWithAuth('/api/servers', {
            method: 'POST',
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.status === 'ok') {
            // 关闭模态框
            closeAddServerModal();
            
            // 重新加载服务器列表
            await loadServers();
        } else {
            // 显示错误信息
            document.getElementById('add-form-error').textContent = result.message || '添加服务器失败';
        }
    } catch (error) {
        console.error('添加服务器失败:', error);
        document.getElementById('add-form-error').textContent = '添加服务器失败，请重试';
    }
}

// 加载服务器列表
export async function loadServers() {
    try {
        // 获取查询参数
        const search = document.getElementById('search-input').value;
        const groupId = document.getElementById('group-filter').value;
        const status = document.getElementById('status-filter').value;
        
        // 构建URL
        let url = `/api/servers?page=${currentPage}&page_size=${pageSize}`;
        if (search) url += `&search=${encodeURIComponent(search)}`;
        if (groupId) url += `&group_id=${groupId}`;
        if (status) url += `&status=${status}`;
        
        // 发送请求
        const response = await fetchWithAuth(url);
        const result = await response.json();
        
        if (result.status === 'ok') {
            // 渲染服务器列表
            renderServerList(result.data, result.total, result.page, pageSize);
        } else {
            console.error('加载服务器列表失败:', result.message);
            document.getElementById('servers-table-body').innerHTML = '<tr><td colspan="11" style="text-align: center; color: red;">加载失败，请重试</td></tr>';
        }
    } catch (error) {
        console.error('加载服务器列表失败:', error);
        document.getElementById('servers-table-body').innerHTML = '<tr><td colspan="11" style="text-align: center; color: red;">加载失败，请重试</td></tr>';
    }
}

// 渲染服务器列表
function renderServerList(servers, total, page, pageSize) {
    const tbody = document.getElementById('servers-table-body');
    
    if (servers.length === 0) {
        tbody.innerHTML = '<tr><td colspan="11" style="text-align: center;">暂无服务器</td></tr>';
        return;
    }
    
    let html = '';
    servers.forEach(server => {
        html += `
            <tr>
                <td>${server.instance_id}</td>
                <td>${server.hostname}</td>
                <td>${server.ip_address}</td>
                <td>${server.os_type} ${server.os_version}</td>
                <td>${server.cpu_model} (${server.cpu_cores}核)</td>
                <td>${server.memory} GB</td>
                <td>${server.disk_capacity} GB</td>
                <td class="status-${server.status}">${getStatusText(server.status)}</td>
                <td>${server.creator || '-'}</td>
                <td>${server.created_at}</td>
                <td>
                    <button class="btn btn-primary" onclick="serverModule.viewServer('${server.instance_id}')">查看</button>
                    <button class="btn btn-warning" onclick="serverModule.editServer('${server.instance_id}')">编辑</button>
                    <button class="btn btn-danger" onclick="serverModule.deleteServer('${server.instance_id}', '${server.hostname}')">删除</button>
                </td>
            </tr>
        `;
    });
    
    tbody.innerHTML = html;
    
    // 更新分页信息
    document.getElementById('page-info').textContent = `第 ${page} 页，共 ${Math.ceil(total / pageSize)} 页`;
    
    // 禁用/启用分页按钮
    document.getElementById('prev-page').disabled = page === 1;
    document.getElementById('next-page').disabled = page >= Math.ceil(total / pageSize);
}

// 获取状态文本
function getStatusText(status) {
    const statusMap = {
        'active': '活跃',
        'inactive': '非活跃',
        'maintenance': '维护中',
        'decommissioned': '已退役'
    };
    return statusMap[status] || status;
}

// 更新分页信息
function updatePagination(currentPage, totalPages) {
    document.getElementById('page-info').textContent = `第 ${currentPage} 页，共 ${totalPages} 页`;
    
    // 禁用/启用分页按钮
    document.getElementById('prev-page').disabled = currentPage === 1;
    document.getElementById('next-page').disabled = currentPage === totalPages;
}

// 加载服务器分组
export async function loadServerGroups() {
    try {
        const response = await fetchWithAuth('/api/servers/groups');
        const result = await response.json();
        
        if (result.status === 'ok') {
            const groupFilter = document.getElementById('group-filter');
            const addGroupSelect = document.getElementById('server-group');
            const editGroupSelect = document.getElementById('edit-server-group');
            
            // 清空现有选项（保留第一个"所有分组"/"无分组"选项）
            groupFilter.innerHTML = '<option value="">所有分组</option>';
            addGroupSelect.innerHTML = '<option value="">无分组</option>';
            editGroupSelect.innerHTML = '<option value="">无分组</option>';
            
            // 添加分组选项
            result.data.forEach(group => {
                // 添加到筛选器
                const filterOption = document.createElement('option');
                filterOption.value = group.id;
                filterOption.textContent = `${group.name} (${group.server_count})`;
                groupFilter.appendChild(filterOption);
                
                // 添加到新增表单
                const addOption = document.createElement('option');
                addOption.value = group.id;
                addOption.textContent = group.name;
                addGroupSelect.appendChild(addOption);
                
                // 添加到编辑表单
                const editOption = document.createElement('option');
                editOption.value = group.id;
                editOption.textContent = group.name;
                editGroupSelect.appendChild(editOption);
            });
            
            // 保存分组列表
            serverGroups = result.data;
        } else {
            console.error('加载服务器分组失败:', result.message);
        }
    } catch (error) {
        console.error('加载服务器分组失败:', error);
    }
}

// 渲染服务器分组
function renderServerGroups(groups) {
    const select = document.getElementById('group-filter');
    
    // 清空现有选项
    select.innerHTML = '<option value="">所有分组</option>';
    
    // 添加新选项
    groups.forEach(group => {
        const option = document.createElement('option');
        option.value = group.id;
        option.textContent = `${group.name} (${group.server_count})`;
        select.appendChild(option);
    });
}

// 搜索服务器
export function searchServers() {
    currentPage = 1;
    loadServers();
}

// 筛选服务器
export function filterServers() {
    currentPage = 1;
    loadServers();
}

// 上一页
export function prevPage() {
    if (currentPage > 1) {
        currentPage--;
        loadServers();
    }
}

// 下一页
export function nextPage() {
    currentPage++;
    loadServers();
}

// 查看服务器详情
export async function viewServer(serverId) {
    try {
        // 获取服务器详情
        const response = await fetchWithAuth(`/api/servers/${serverId}`);
        const result = await response.json();
        
        if (result.status === 'ok') {
            const server = result.data;
            
            // 填充详情数据
            document.getElementById('detail-instance-id').textContent = server.instance_id;
            document.getElementById('detail-hostname').textContent = server.hostname;
            document.getElementById('detail-ip_address').textContent = server.ip_address;
            document.getElementById('detail-os').textContent = `${server.os_type} ${server.os_version}`;
            document.getElementById('detail-cpu_model').textContent = server.cpu_model;
            document.getElementById('detail-cpu_cores').textContent = server.cpu_cores;
            document.getElementById('detail-memory').textContent = `${server.memory} GB`;
            document.getElementById('detail-disk_capacity').textContent = `${server.disk_capacity} GB`;
            document.getElementById('detail-status').textContent = server.status;
            
            // 获取分组名称
            const group = serverGroups.find(g => g.id === server.group_id);
            document.getElementById('detail-group').textContent = group ? group.name : '无';
            
            document.getElementById('detail-creator').textContent = server.creator || '-';
            document.getElementById('detail-created_at').textContent = server.created_at;
            document.getElementById('detail-updated_at').textContent = server.updated_at;
            
            // 显示模态框
            const modal = document.getElementById('detail-server-modal');
            modal.style.display = 'block';
        } else {
            alert(result.message || '获取服务器详情失败');
        }
    } catch (error) {
        console.error('获取服务器详情失败:', error);
        alert('获取服务器详情失败，请重试');
    }
}

// 编辑服务器
export async function editServer(serverId) {
    try {
        // 获取服务器详情
        const response = await fetchWithAuth(`/api/servers/${serverId}`);
        const result = await response.json();
        
        if (result.status === 'ok') {
            const server = result.data;
            // 填充表单
            document.getElementById('edit-server-id').value = server.id;
            document.getElementById('edit-server-hostname').value = server.hostname;
            document.getElementById('edit-server-ip').value = server.ip_address;
            document.getElementById('edit-server-os-type').value = server.os_type;
            document.getElementById('edit-server-os-version').value = server.os_version;
            document.getElementById('edit-server-cpu-model').value = server.cpu_model;
            document.getElementById('edit-server-cpu-cores').value = server.cpu_cores;
            document.getElementById('edit-server-memory').value = server.memory;
            document.getElementById('edit-server-disk').value = server.disk_capacity;
            document.getElementById('edit-server-status').value = server.status;
            document.getElementById('edit-server-group').value = server.group_id || '';
            
            // 打开模态框
            openEditServerModal();
        }
    } catch (error) {
        console.error('获取服务器详情失败:', error);
        alert('获取服务器详情失败，请重试');
    }
}

// 删除服务器
export async function deleteServer(instanceId, hostname) {
    if (confirm(`确定要删除服务器 "${hostname}" 吗？`)) {
        try {
            const response = await fetchWithAuth(`/api/servers/${instanceId}`, {
                method: 'DELETE'
            });
            
            const result = await response.json();
            
            if (result.status === 'ok') {
                // 成功后刷新列表
                await loadServers();
            } else {
                // 显示错误信息
                alert(result.message || '删除服务器失败');
            }
        } catch (error) {
            console.error('删除服务器失败:', error);
            alert('删除服务器失败，请重试');
        }
    }
}

// 打开编辑服务器模态框
export function openEditServerModal() {
    const modal = document.getElementById('edit-server-modal');
    modal.style.display = 'block';
    document.getElementById('edit-form-error').textContent = '';
}

// 关闭编辑服务器模态框
export function closeEditServerModal() {
    const modal = document.getElementById('edit-server-modal');
    modal.style.display = 'none';
}

// 关闭服务器详情模态框
export function closeDetailServerModal() {
    const modal = document.getElementById('detail-server-modal');
    modal.style.display = 'none';
}
