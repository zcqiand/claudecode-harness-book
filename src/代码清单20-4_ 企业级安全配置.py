from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime
import hashlib
import json

class PermissionLevel(Enum):
    NONE = "none"           # 无权限
    READ = "read"           # 只读
    WRITE = "write"         # 读写
    EXECUTE = "execute"     # 执行
    ADMIN = "admin"         # 管理

class DataClassification(Enum):
    PUBLIC = "public"       # 公开
    INTERNAL = "internal"   # 内部
    CONFIDENTIAL = "confidential"  # 机密
    RESTRICTED = "restricted"      # 高度机密

@dataclass
class SecurityPolicy:
    """安全策略配置"""
    require_approval_for_write: bool = True
    require_approval_for_delete: bool = True
    allow_external_data: bool = False
    max_token_per_session: int = 100000
    audit_all_operations: bool = True
    encryption_required: bool = True

@dataclass
class AuditLogEntry:
    """审计日志条目"""
    timestamp: str
    user: str
    operation: str
    resource: str
    result: str
    details: Dict[str, Any] = field(default_factory=dict)

class EnterpriseSecurityManager:
    """企业级安全管理器"""
    
    def __init__(self, policy: Optional[SecurityPolicy] = None):
        self.policy = policy or SecurityPolicy()
        self.audit_log: List[AuditLogEntry] = []
        self.user_permissions: Dict[str, Dict[str, PermissionLevel]] = {}
        self.resource_policies: Dict[str, Dict[str, Any]] = {}
    
    def check_permission(
        self,
        user: str,
        operation: str,
        resource: str
    ) -> bool:
        """检查用户权限"""
        user_perms = self.user_permissions.get(user, {})
        resource_perms = user_perms.get(resource, PermissionLevel.NONE)
        
        op_to_level = {
            "read": PermissionLevel.READ,
            "write": PermissionLevel.WRITE,
            "delete": PermissionLevel.EXECUTE,
            "execute": PermissionLevel.EXECUTE,
            "admin": PermissionLevel.ADMIN
        }
        
        required_level = op_to_level.get(operation, PermissionLevel.NONE)
        
        # 检查基本权限
        if resource_perms.value < required_level.value:
            self._log_operation(user, operation, resource, "DENIED", 
                              {"reason": "insufficient_permission"})
            return False
        
        # 检查特殊策略
        if operation == "write" and self.policy.require_approval_for_write:
            self._log_operation(user, operation, resource, "PENDING_APPROVAL",
                              {"policy": "requires_approval"})
            return False
        
        if operation == "delete" and self.policy.require_approval_for_delete:
            self._log_operation(user, operation, resource, "PENDING_APPROVAL",
                              {"policy": "requires_approval"})
            return False
        
        self._log_operation(user, operation, resource, "ALLOWED", {})
        return True
    
    def classify_data(self, resource: str, classification: DataClassification):
        """数据分类"""
        if resource not in self.resource_policies:
            self.resource_policies[resource] = {}
        
        self.resource_policies[resource]["classification"] = classification.value
        
        # 根据分类自动应用策略
        if classification in [DataClassification.CONFIDENTIAL, DataClassification.RESTRICTED]:
            self.resource_policies[resource]["encryption_required"] = True
            self.resource_policies[resource]["audit_all_access"] = True
            self.resource_policies[resource]["max_retention_days"] = 30
    
    def check_data_policy(self, resource: str, operation: str) -> Dict[str, Any]:
        """检查数据策略"""
        policies = self.resource_policies.get(resource, {})
        
        result = {
            "allowed": True,
            "conditions": [],
            "warnings": []
        }
        
        # 检查加密要求
        if policies.get("encryption_required") and operation in ["write", "read"]:
            result["conditions"].append("encryption_required")
        
        # 检查审计要求
        if policies.get("audit_all_access"):
            result["conditions"].append("full_audit_required")
        
        # 检查保留期限
        if policies.get("max_retention_days"):
            result["conditions"].append(f"retention_limit_{policies['max_retention_days']}_days")
        
        return result
    
    def set_user_permission(
        self,
        user: str,
        resource: str,
        level: PermissionLevel
    ):
        """设置用户权限"""
        if user not in self.user_permissions:
            self.user_permissions[user] = {}
        self.user_permissions[user][resource] = level
    
    def _log_operation(
        self,
        user: str,
        operation: str,
        resource: str,
        result: str,
        details: Dict[str, Any]
    ):
        """记录操作日志"""
        entry = AuditLogEntry(
            timestamp=datetime.now().isoformat(),
            user=user,
            operation=operation,
            resource=resource,
            result=result,
            details=details
        )
        self.audit_log.append(entry)
        
        if self.policy.audit_all_operations:
            print(f"[审计] {entry.timestamp} | {user} | {operation} | {resource} | {result}")
    
    def get_audit_report(
        self,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        user: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """获取审计报告"""
        filtered = self.audit_log
        
        if user:
            filtered = [e for e in filtered if e.user == user]
        
        return [
            {
                "timestamp": e.timestamp,
                "user": e.user,
                "operation": e.operation,
                "resource": e.resource,
                "result": e.result,
                "details": e.details
            }
            for e in filtered
        ]
    
    def export_audit_log(self, filepath: str):
        """导 出审计日志"""
        with open(filepath, 'w', encoding='utf-8') as f:
            for entry in self.audit_log:
                f.write(json.dumps({
                    "timestamp": entry.timestamp,
                    "user": entry.user,
                    "operation": entry.operation,
                    "resource": entry.resource,
                    "result": entry.result,
                    "details": entry.details
                }, ensure_ascii=False) + '\n')

# 使用示例
security = EnterpriseSecurityManager()

# 设置用户权限
security.set_user_permission("developer-001", "src/", PermissionLevel.WRITE)
security.set_user_permission("developer-001", "tests/", PermissionLevel.READ)
security.set_user_permission("developer-001", "config/secrets.json", PermissionLevel.NONE)

# 设置数据分类
security.classify_data("config/secrets.json", DataClassification.RESTRICTED)
security.classify_data("user_data/", DataClassification.CONFIDENTIAL)

# 测试权限检查
print("=== 权限检查测试 ===")
test_cases = [
    ("developer-001", "read", "src/main.py"),
    ("developer-001", "write", "src/main.py"),
    ("developer-001", "read", "config/secrets.json"),
    ("developer-001", "write", "config/secrets.json"),
]

for user, op, resource in test_cases:
    allowed = security.check_permission(user, op, resource)
    print(f"{user} {op} {resource}: {'允许' if allowed else '拒绝'}")

# 检查数据策略
print("\n=== 数据策略检查 ===")
policy_result = security.check_data_policy("config/secrets.json", "write")
print(f"写入 config/secrets.json 的策略要求: {policy_result}")

# 查看审计日志
print("\n=== 审计日志（最近5条） ===")
for entry in security.audit_log[-5:]:
    print(f"{entry.timestamp} | {entry.user} | {entry.operation} | {entry.resource} | {entry.result}")