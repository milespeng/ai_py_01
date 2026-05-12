# 告警模块
import yaml
import os
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from model.alert import AlertRule, Alert
from config import get_config

# 获取配置
config = get_config()

# 加载告警规则
def load_alert_rules() -> Dict[str, Any]:
    """从文件加载告警规则"""
    # 获取告警规则文件路径
    alert_rules_file = config.ALERT_CONFIG['alert_rules_file']
    
    # 检查文件是否存在
    if not os.path.exists(alert_rules_file):
        raise FileNotFoundError(f"告警规则文件 {alert_rules_file} 不存在")
    
    # 读取并解析YAML文件
    with open(alert_rules_file, 'r', encoding='utf-8') as f:
        alert_rules = yaml.safe_load(f)
    
    return alert_rules

# 初始化告警规则到数据库
def init_alert_rules(db: Session) -> None:
    """初始化告警规则到数据库"""
    # 加载告警规则
    alert_rules_data = load_alert_rules()
    
    # 遍历告警规则
    for rule_data in alert_rules_data.get('alert_rules', []):
        # 检查规则是否已存在
        existing_rule = db.query(AlertRule).filter(AlertRule.name == rule_data['name']).first()
        
        if existing_rule:
            # 更新现有规则
            existing_rule.resource_type = rule_data['resource_type']
            existing_rule.metric_name = rule_data['metric_name']
            existing_rule.operator = rule_data['operator']
            existing_rule.threshold = rule_data['threshold']
            existing_rule.severity = rule_data['severity']
            existing_rule.enabled = rule_data.get('enabled', True)
        else:
            # 创建新规则
            new_rule = AlertRule(
                name=rule_data['name'],
                resource_type=rule_data['resource_type'],
                metric_name=rule_data['metric_name'],
                operator=rule_data['operator'],
                threshold=rule_data['threshold'],
                severity=rule_data['severity'],
                enabled=rule_data.get('enabled', True)
            )
            db.add(new_rule)
    
    # 提交更改
    db.commit()

# 评估告警条件
def evaluate_alert_conditions(
    db: Session,
    resource_type: str,
    resource_id: int,
    metric_name: str,
    metric_value: float
) -> List[Alert]:
    """评估告警条件，生成告警"""
    # 获取相关告警规则
    rules = db.query(AlertRule).filter(
        AlertRule.resource_type == resource_type,
        AlertRule.metric_name == metric_name,
        AlertRule.enabled == True
    ).all()
    
    generated_alerts = []
    
    # 遍历规则，评估条件
    for rule in rules:
        # 评估告警条件
        condition_met = False
        if rule.operator == '>':
            condition_met = metric_value > rule.threshold
        elif rule.operator == '<':
            condition_met = metric_value < rule.threshold
        elif rule.operator == '>=':
            condition_met = metric_value >= rule.threshold
        elif rule.operator == '<=':
            condition_met = metric_value <= rule.threshold
        elif rule.operator == '==':
            condition_met = metric_value == rule.threshold
        elif rule.operator == '!=':
            condition_met = metric_value != rule.threshold
        
        # 如果条件满足，生成告警
        if condition_met:
            # 检查是否已有未解决的相同告警
            existing_alert = db.query(Alert).filter(
                Alert.rule_id == rule.id,
                Alert.resource_id == resource_id,
                Alert.status == 'triggered'
            ).first()
            
            if not existing_alert:
                # 创建新告警
                alert = Alert(
                    rule_id=rule.id,
                    resource_id=resource_id,
                    resource_type=resource_type,
                    metric_value=metric_value,
                    severity=rule.severity,
                    status='triggered',
                    message=f"{resource_type} {resource_id} {metric_name} {rule.operator} {rule.threshold}, 当前值: {metric_value}"
                )
                db.add(alert)
                generated_alerts.append(alert)
    
    # 提交更改
    if generated_alerts:
        db.commit()
    
    return generated_alerts

# 获取告警列表
def get_alerts(
    db: Session,
    status: str = None,
    severity: str = None,
    resource_type: str = None,
    resource_id: int = None,
    page: int = 1,
    page_size: int = 10
) -> Dict[str, Any]:
    """获取告警列表"""
    # 构建查询
    query = db.query(Alert)
    
    # 添加过滤条件
    if status:
        query = query.filter(Alert.status == status)
    if severity:
        query = query.filter(Alert.severity == severity)
    if resource_type:
        query = query.filter(Alert.resource_type == resource_type)
    if resource_id:
        query = query.filter(Alert.resource_id == resource_id)
    
    # 计算总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    alerts = query.order_by(Alert.created_at.desc()).offset(offset).limit(page_size).all()
    
    # 返回结果
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "data": alerts
    }

# 确认告警
def acknowledge_alert(db: Session, alert_id: int, user_id: int) -> Alert:
    """确认告警"""
    # 获取告警
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise ValueError(f"告警 {alert_id} 不存在")
    
    # 更新告警状态
    alert.status = 'acknowledged'
    db.commit()
    
    return alert

# 解决告警
def resolve_alert(db: Session, alert_id: int, user_id: int) -> Alert:
    """解决告警"""
    # 获取告警
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise ValueError(f"告警 {alert_id} 不存在")
    
    # 更新告警状态
    alert.status = 'resolved'
    db.commit()
    
    return alert
