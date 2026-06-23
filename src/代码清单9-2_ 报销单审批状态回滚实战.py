from enum import Enum

class ExpenseStatus(Enum):
    DRAFT = "draft"           # 草稿
    SUBMITTED = "submitted"   # 已提交
    APPROVED = "approved"    # 已审批
    REJECTED = "rejected"    # 已拒绝
    REIMBURSED = "reimbursed" # 已报销

class ExpenseRecord:
    """报销单记录"""
    def __init__(self, expense_id: str, submitter: str):
        self.expense_id = expense_id
        self.submitter = submitter
        self.status = ExpenseStatus.DRAFT
        self.amount = 0.0
        self.approval_history = []

    def to_dict(self):
        return {
            "expense_id": self.expense_id,
            "submitter": self.submitter,
            "status": self.status.value,
            "amount": self.amount,
            "approval_history": self.approval_history
        }

class ExpenseApprovalSystem:
    """报销审批系统（带回滚支持）"""

    def __init__(self):
        self.rollback_mgr = RollbackManager("./expense_rollback_data")
        self.expenses = {}

    def create_expense(self, expense_id: str, submitter: str) -> ExpenseRecord:
        """创建报销单"""
        record = ExpenseRecord(expense_id, submitter)
        self.expenses[expense_id] = record

        # 初始化时创建检查点
        self.rollback_mgr.current_state = record.to_dict()
        self.rollback_mgr.checkpoint(f"创建报销单 {expense_id}")

        return record

    def update_status(self, expense_id: str, new_status: ExpenseStatus,
                      approver: str = None, comment: str = "") -> bool:
        """更新报销单状态（自动记录变更）"""
        if expense_id not in self.expenses:
            return False

        record = self.expenses[expense_id]
        old_status = record.status

        # 记录变更到回滚管理器
        self.rollback_mgr.record_change(
            f"expense.{expense_id}.status",
            old_value=old_status.value,
            new_value=new_status.value,
            description=f"状态变更: {old_status.value} -> {new_status.value}"
        )

        # 更新状态
        record.status = new_status
        if approver:
            record.approval_history.append({
                "approver": approver,
                "action": new_status.value,
                "comment": comment
            })

        return True

    def rollback_last_change(self, expense_id: str) -> bool:
        """回滚上一次状态变更"""
        if expense_id not in self.expenses:
            return False

        # 增量回滚
        result = self.rollback_mgr.rollback_incremental()
        if result:
            # 重新加载状态
            record = self.expenses[expense_id]
            state = self.rollback_mgr.current_state
            record.status = ExpenseStatus(state.get("status", "draft"))
        return result

    def submit_expense(self, expense_id: str) -> bool:
        """提交报销单"""
        record = self.expenses.get(expense_id)
        if not record or record.status != ExpenseStatus.DRAFT:
            return False

        # 创建快照后再提交
        self.rollback_mgr.checkpoint(f"提交前快照 {expense_id}")
        return self.update_status(expense_id, ExpenseStatus.SUBMITTED)

    def approve_expense(self, expense_id: str, approver: str) -> bool:
        """审批通过"""
        record = self.expenses.get(expense_id)
        if not record or record.status != ExpenseStatus.SUBMITTED:
            return False

        return self.update_status(
            expense_id,
            ExpenseStatus.APPROVED,
            approver=approver,
            comment="审批通过"
        )

    def reject_expense(self, expense_id: str, approver: str, reason: str) -> bool:
        """审批拒绝"""
        record = self.expenses.get(expense_id)
        if not record or record.status != ExpenseStatus.SUBMITTED:
            return False

        return self.update_status(
            expense_id,
            ExpenseStatus.REJECTED,
            approver=approver,
            comment=reason
        )


if __name__ == "__main__":
    system = ExpenseApprovalSystem()

    # 创建报销单
    exp = system.create_expense("EXP-20250615-001", "张三")
    print(f"创建: {exp.expense_id}, 状态: {exp.status.value}")

    # 提交报销单
    system.submit_expense("EXP-20250615-001")
    print(f"提交后状态: {exp.status.value}")

    # 模拟：审批过程中发现金额错误，需要回滚
    print("\n--- 模拟：审批中发现金额错误，回滚 ---")
    system.rollback_last_change("EXP-20250615-001")
    print(f"回滚后状态: {exp.status.value}")