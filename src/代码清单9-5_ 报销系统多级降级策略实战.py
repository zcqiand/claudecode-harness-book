from enum import Enum

class ServiceLevel(Enum):
    FULL = "full"         # 完整服务
    STANDARD = "standard"  # 标准服务
    BASIC = "basic"       # 基础服务
    MINIMAL = "minimal"   # 最小服务
    OFFLINE = "offline"   # 离线模式

class ExpenseServiceHealthMonitor:
    """报销服务健康监控（多级降级）"""

    def __init__(self):
        self.current_level = ServiceLevel.FULL
        self.failure_counts = {
            "ai_approval": 0,    # AI审批模块
            "pdf_export": 0,     # PDF导出模块
            "email_notify": 0,    # 邮件通知模块
            "backup_sync": 0     # 备份同步模块
        }
        self.level_thresholds = {
            "ai_approval": 3,    # 连续失败3次降级
            "pdf_export": 2,
            "email_notify": 5,
            "backup_sync": 10
        }

    def record_failure(self, module: str):
        """记录模块失败"""
        self.failure_counts[module] = self.failure_counts.get(module, 0) + 1
        self._evaluate_level()

    def record_success(self, module: str):
        """记录模块成功，重置计数"""
        self.failure_counts[module] = 0
        self._evaluate_level()

    def _evaluate_level(self):
        """评估当前服务级别"""
        max_failures = max(self.failure_counts.values())

        old_level = self.current_level

        if max_failures == 0:
            self.current_level = ServiceLevel.FULL
        elif max_failures < 2:
            self.current_level = ServiceLevel.STANDARD
        elif max_failures < 5:
            self.current_level = ServiceLevel.BASIC
        elif max_failures < 10:
            self.current_level = ServiceLevel.MINIMAL
        else:
            self.current_level = ServiceLevel.OFFLINE

        if old_level != self.current_level:
            print(f"[降级] 服务级别: {old_level.value} -> {self.current_level.value}")

    def get_approval_mode(self) -> str:
        """获取当前审批模式（根据服务级别）"""
        modes = {
            ServiceLevel.FULL: "AI自动审批 + 人工复核",
            ServiceLevel.STANDARD: "AI自动审批",
            ServiceLevel.BASIC: "规则引擎审批",
            ServiceLevel.MINIMAL: "纯人工审批",
            ServiceLevel.OFFLINE: "暂停审批，仅记录"
        }
        return modes[self.current_level]

    def get_export_format(self) -> str:
        """获取当前可用的导出格式"""
        if self.current_level == ServiceLevel.FULL:
            return "pdf, excel, csv"
        elif self.current_level == ServiceLevel.STANDARD:
            return "pdf, excel"
        elif self.current_level == ServiceLevel.BASIC:
            return "excel"
        else:
            return "csv"


class ExpenseApprovalService:
    """报销审批服务（支持多级降级）"""

    def __init__(self):
        self.health_monitor = ExpenseServiceHealthMonitor()

    @degrade_on_failure(
        fallback_func=lambda expense_id: {"status": "pending_manual", "method": "rule_engine"},
        fallback_value={"status": "pending", "method": "manual"},
        service_name="ai_approval"
    )
    def auto_approve(self, expense_id: str, amount: float) -> dict:
        """AI自动审批（可降级）"""
        # 模拟AI审批服务调用
        if amount > 5000:
            raise Exception("AI审批超时")
        return {"status": "auto_approved", "method": "ai", "expense_id": expense_id}

    def approve_expense(self, expense_id: str, amount: float) -> dict:
        """统一审批入口（根据当前服务级别自动选择模式）"""
        mode = self.health_monitor.get_approval_mode()
        print(f"[审批] 当前模式: {mode}")

        if "AI" in mode:
            try:
                result = self.auto_approve(expense_id, amount)
                self.health_monitor.record_success("ai_approval")
                return result
            except Exception as e:
                self.health_monitor.record_failure("ai_approval")
                # 降级到规则引擎
                return self._rule_engine_approve(expense_id, amount)
        elif "规则引擎" in mode:
            return self._rule_engine_approve(expense_id, amount)
        else:
            return {"status": "pending_manual", "method": "manual", "expense_id": expense_id}

    def _rule_engine_approve(self, expense_id: str, amount: float) -> dict:
        """规则引擎审批（降级方案）"""
        # 简单规则：金额<=1000直接通过
        if amount <= 1000:
            return {"status": "rule_approved", "method": "rule_engine", "expense_id": expense_id}
        return {"status": "pending_manual", "method": "rule_engine", "expense_id": expense_id}


if __name__ == "__main__":
    service = ExpenseApprovalService()

    # 测试正常流程
    print("=== 正常审批 ===")
    result = service.approve_expense("EXP-001", 500.0)
    print(f"结果: {result}")
    print(f"可导出格式: {service.health_monitor.get_export_format()}")

    # 模拟AI服务故障，触发降级
    print("\n=== 模拟：AI审批连续失败，触发降级 ===")
    for i in range(4):
        print(f"\n--- 第{i+1}次提交 ---")
        result = service.approve_expense(f"EXP-00{i+2}", 8000.0)
        print(f"结果: {result}")
        print(f"当前审批模式: {service.health_monitor.get_approval_mode()}")