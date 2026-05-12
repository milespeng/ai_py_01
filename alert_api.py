#!/usr/bin/env python3
"""
告警API脚本

功能：
1. 通过登录接口获取JWT token
2. 使用token通过API写入告警信息

用法：
python3 alert_api.py --username admin --password password --resource-id SERVER-001 --resource-type server --metric-value 95 --severity critical --message "服务器CPU使用率过高"

依赖：
pip install requests argparse
"""

import requests
import argparse
import json
import random
import time

# 配置
BASE_URL = "http://localhost:8888"
LOGIN_ENDPOINT = "/api/auth/login"
ALERT_ENDPOINT = "/api/alerts"


def get_token(username, password):
    """
    通过登录接口获取JWT token
    
    Args:
        username: 用户名
        password: 密码
    
    Returns:
        str: JWT token
    """
    print(f"正在获取token...")
    
    login_url = f"{BASE_URL}{LOGIN_ENDPOINT}"
    
    payload = {
        "username": username,
        "password": password
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(login_url, json=payload, headers=headers, verify=False)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("status") == "ok":
            token = result.get("data", {}).get("access_token")
            print("获取token成功！")
            return token
        else:
            print(f"获取token失败: {result.get('message')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"获取token时发生错误: {str(e)}")
        return None


def create_alert(token, resource_id, resource_type, metric_value, severity, message, rule_id=None, status="triggered"):
    """
    使用token通过API创建告警信息
    
    Args:
        token: JWT token
        resource_id: 资源ID
        resource_type: 资源类型
        metric_value: 指标值
        severity: 严重程度
        message: 告警信息
        rule_id: 规则ID（可选）
        status: 告警状态（可选，默认triggered）
    
    Returns:
        dict: 响应结果
    """
    print(f"正在创建告警...")
    
    alert_url = f"{BASE_URL}{ALERT_ENDPOINT}"
    
    payload = {
        "resource_id": resource_id,
        "resource_type": resource_type,
        "metric_value": metric_value,
        "severity": severity,
        "message": message,
        "status": status
    }
    
    if rule_id:
        payload["rule_id"] = rule_id
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.post(alert_url, json=payload, headers=headers, verify=False)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("status") == "ok":
            print("告警创建成功！")
            print(f"告警ID: {result.get('data', {}).get('instance_id')}")
            return result
        else:
            print(f"告警创建失败: {result.get('message')}")
            return result
    except requests.exceptions.RequestException as e:
        print(f"创建告警时发生错误: {str(e)}")
        return None


def generate_random_alerts(token, count=5):
    """
    生成随机告警信息
    
    Args:
        token: JWT token
        count: 生成的告警数量，默认5条
    """
    print(f"正在生成{count}条随机告警信息...")
    
    # 随机资源类型
    resource_types = ["server", "network", "storage", "storage_device", "network_device"]
    
    # 随机严重程度
    severities = ["info", "warning", "critical"]
    
    # 随机告警信息模板
    message_templates = [
        "{resource_type} {resource_id} {metric_name} {operator} {threshold}",
        "{resource_type} {resource_id} {metric_name}异常，当前值: {value}",
        "{resource_type} {resource_id} {metric_name}超过阈值",
        "{resource_type} {resource_id} {metric_name}低于阈值",
        "{resource_type} {resource_id} {metric_name}波动较大"
    ]
    
    # 随机指标名称
    metric_names = ["CPU使用率", "内存使用率", "磁盘使用率", "网络带宽", "响应时间", "连接数", "温度"]
    
    # 随机运算符
    operators = ["超过", "低于", "等于"]
    
    # 生成随机告警
    for i in range(count):
        # 随机资源ID
        resource_id = f"{random.choice(['SERVER', 'NETWORK', 'STORAGE', 'DEV'])}-{random.randint(100, 999)}"
        
        # 随机资源类型
        resource_type = random.choice(resource_types)
        
        # 随机指标值
        metric_value = round(random.uniform(10, 100), 2)
        
        # 随机严重程度
        severity = random.choice(severities)
        
        # 随机指标名称
        metric_name = random.choice(metric_names)
        
        # 随机运算符
        operator = random.choice(operators)
        
        # 随机阈值
        threshold = round(random.uniform(50, 90), 2)
        
        # 随机消息模板
        message_template = random.choice(message_templates)
        
        # 生成消息
        message = message_template.format(
            resource_type=resource_type,
            resource_id=resource_id,
            metric_name=metric_name,
            operator=operator,
            threshold=threshold,
            value=metric_value
        )
        
        # 打印生成的告警信息
        print(f"\n生成告警 {i+1}/{count}:")
        print(f"  资源ID: {resource_id}")
        print(f"  资源类型: {resource_type}")
        print(f"  指标值: {metric_value}")
        print(f"  严重程度: {severity}")
        print(f"  告警信息: {message}")
        
        # 创建告警
        result = create_alert(
            token=token,
            resource_id=resource_id,
            resource_type=resource_type,
            metric_value=metric_value,
            severity=severity,
            message=message
        )
        
        # 随机延迟，避免请求过于集中
        time.sleep(random.uniform(0.1, 0.5))
    
    print(f"\n{count}条随机告警信息生成完成！")


def main():
    """
    主函数
    """
    parser = argparse.ArgumentParser(description="告警API脚本")
    
    # 登录参数
    parser.add_argument("--username", default="admin", help="用户名")
    parser.add_argument("--password", default="admin123", help="密码")
    
    # 模式选择
    parser.add_argument("--random", action="store_true", help="生成随机告警信息")
    parser.add_argument("--count", type=int, default=10, help="生成的随机告警数量，默认10条")
    
    # 告警参数
    parser.add_argument("--resource-id", help="资源ID")
    parser.add_argument("--resource-type", help="资源类型")
    parser.add_argument("--metric-value", type=float, help="指标值")
    parser.add_argument("--severity", choices=["info", "warning", "critical"], default="warning", help="严重程度")
    parser.add_argument("--message", help="告警信息")
    parser.add_argument("--rule-id", help="规则ID")
    parser.add_argument("--status", choices=["triggered", "acknowledged", "resolved"], default="triggered", help="告警状态")
    
    args = parser.parse_args()
    
    # 获取token
    token = get_token(args.username, args.password)
    if not token:
        print("无法获取token，退出脚本")
        return
    
    # 生成随机告警
    if args.random:
        generate_random_alerts(token, args.count)
    else:
        # 验证必填参数
        if not args.resource_id or not args.resource_type or args.metric_value is None or not args.message:
            print("错误：缺少必填参数")
            print("使用 --random 参数生成随机告警，或提供以下参数：--resource-id --resource-type --metric-value --message")
            return
        
        # 创建告警
        result = create_alert(
            token=token,
            resource_id=args.resource_id,
            resource_type=args.resource_type,
            metric_value=args.metric_value,
            severity=args.severity,
            message=args.message,
            rule_id=args.rule_id,
            status=args.status
        )
        
        if result:
            print("\n响应详情:")
            print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
