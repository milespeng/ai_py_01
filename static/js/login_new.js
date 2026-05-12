// 工具函数：获取当前用户
export function getCurrentUser() {
    try {
        const userStr = localStorage.getItem('user');
        return userStr ? JSON.parse(userStr) : null;
    } catch (error) {
        console.error('获取用户信息失败:', error);
        return null;
    }
}

// 工具函数：获取访问令牌
export function getAccessToken() {
    try {
        return localStorage.getItem('access_token');
    } catch (error) {
        console.error('获取访问令牌失败:', error);
        return null;
    }
}

// 工具函数：检查是否已登录
export function isLoggedIn() {
    return !!getAccessToken();
}

// 工具函数：登出
export function logout() {
    try {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
    } catch (error) {
        console.error('登出失败:', error);
    }
}

// 工具函数：发送带认证的请求
export async function fetchWithAuth(url, options = {}) {
    try {
        const token = getAccessToken();
        if (!token) {
            logout();
            throw new Error('未登录');
        }
        
        const headers = {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
            ...options.headers
        };
        
        const response = await fetch(url, {
            ...options,
            headers
        });
        
        if (response.status === 401) {
            // Token过期或无效
            logout();
            throw new Error('认证失败');
        }
        
        return response;
    } catch (error) {
        console.error('发送认证请求失败:', error);
        throw error;
    }
}

// 登录页面脚本 - 仅在登录页面执行
console.log('Login script loaded');
if (typeof window !== 'undefined' && window.location) {
    console.log('Current path:', window.location.pathname);
    if (window.location.pathname === '/' || window.location.pathname === '/login' || window.location.pathname === '/login.html') {
        console.log('Login page detected, initializing...');
        // DOM加载完成后执行
        if (typeof document !== 'undefined' && document.addEventListener) {
            document.addEventListener('DOMContentLoaded', function() {
                try {
                    console.log('DOM loaded, searching for elements...');
                    const loginForm = document.getElementById('login-form');
                    const errorMessage = document.getElementById('error-message');
                    
                    console.log('Login form found:', !!loginForm);
                    console.log('Error message found:', !!errorMessage);
                    
                    // 只有在登录表单存在时才添加事件监听器
                    if (loginForm && errorMessage) {
                        console.log('Adding form submit listener...');
                        // 表单提交事件处理
                        loginForm.addEventListener('submit', async function(e) {
                            console.log('Form submit event triggered');
                            e.preventDefault();
                            
                            // 清除之前的错误信息
                            errorMessage.textContent = '';
                            
                            // 获取表单数据
                            const formData = new FormData(loginForm);
                            const username = formData.get('username');
                            const password = formData.get('password');
                            
                            console.log('Login attempt with username:', username);
                            
                            try {
                                // 使用JSON数据方式发送请求（不包含XSRF令牌，因为XSRF保护已禁用）
                                // 发送登录请求
                                console.log('Sending login request...');
                                const response = await fetch('/api/auth/login', {
                                    method: 'POST',
                                    headers: {
                                        'Content-Type': 'application/json',
                                    },
                                    body: JSON.stringify({
                                        username: username,
                                        password: password
                                    })
                                });
                                
                                console.log('Login request response status:', response.status);
                                
                                // 解析响应
                                const result = await response.json();
                                console.log('Login response:', result);
                                
                                if (result.status === 'ok') {
                                    // 登录成功，保存token并跳转到仪表盘
                                    console.log('Login successful, redirecting to dashboard...');
                                    localStorage.setItem('access_token', result.data.access_token);
                                    localStorage.setItem('user', JSON.stringify(result.data.user));
                                    window.location.href = '/dashboard';
                                } else {
                                    // 登录失败，显示错误信息
                                    console.log('Login failed:', result.message);
                                    errorMessage.textContent = result.message || '登录失败';
                                }
                            } catch (error) {
                                // 网络错误或其他异常
                                console.error('Login error:', error);
                                errorMessage.textContent = '登录失败，请检查网络连接';
                            }
                        });
                    }
                } catch (error) {
                    // 捕获任何可能的错误，确保不会影响其他页面
                    console.error('Login script error:', error);
                }
            });
        }
    }
}
