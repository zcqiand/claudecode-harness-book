"""
报销单状态机异常排查脚本
用于排查状态转换失败的问题
"""
import logging
from enum import Enum
from typing import Optional, Dict, List
from dataclasses import dataclass

logger = logging.getLogger("expense_state_machine")

class ExpenseStatus(Enum):
    """报销单状态枚举"""
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"

@dataclass
class StateTransition:
    """状态转换记录"""
    from_status: ExpenseStatus
    to_status: ExpenseStatus
    timestamp: str
    triggered_by: str

class ExpenseStateMachine:
    """
    报销单状态机
    规范：draft -> submitted -> approved/rejected
    """
    VALID_TRANSITIONS = {
        ExpenseStatus.DRAFT: [ExpenseStatus.SUBMITTED],
        ExpenseStatus.SUBMITTED: [ExpenseStatus.APPROVED, ExpenseStatus.REJECTED],
        ExpenseStatus.APPROVED: [],  # 终态，不可转换
        ExpenseStatus.REJECTED: [ExpenseStatus.DRAFT],  # 被拒绝后可重新起草
    }

    def __init__(self, report_id: str):
        self.report_id = report_id
        self.current_status = ExpenseStatus.DRAFT
        self.transition_history: List[StateTransition] = []

    def can_transition(self, to_status: ExpenseStatus) -> bool:
        """检查是否可以从当前状态转换到目标状态"""
        valid_targets = self.VALID_TRANSITIONS.get(self.current_status, [])
        return to_status in valid_targets

    def transition_to(self, to_status: ExpenseStatus, triggered_by: str) -> bool:
        """
        执行状态转换
        返回True表示转换成功，False表示被阻止
        """
        logger.info(
            f"状态转换请求: report={self.report_id}, "
            f"from={self.current_status.value}, to={to_status.value}, "
            f"triggered_by={triggered_by}"
        )

        if not self.can_transition(to_status):
            logger.warning(
                f"状态转换被阻止: report={self.report_id}, "
                f"当前状态={self.current_status.value}, "
                f"目标状态={to_status.value}, "
                f"有效目标={[s.value for s in self.VALID_TRANSITIONS.get(self.current_status, [])]}"
            )
            return False

        old_status = self.current_status
        self.current_status = to_status
        self.transition_history.append(StateTransition(
            from_status=old_status,
            to_status=to_status,
            timestamp="2024-01-15T10:23:45Z",
            triggered_by=triggered_by
        ))

        logger.info(
            f"状态转换成功: report={self.report_id}, "
            f"from={old_status.value}, to={to_status.value}"
        )
        return True

    def get_status(self) -> ExpenseStatus:
        """获取当前状态"""
        return self.current_status

    def get_history(self) -> List[Dict]:
        """获取转换历史"""
        return [
            {
                "from": t.from_status.value,
                "to": t.to_status.value,
                "timestamp": t.timestamp,
                "triggered_by": t.triggered_by
            }
            for t in self.transition_history
        ]

# 使用示例：排查状态机异常
def debug_state_machine_issue():
    sm = ExpenseStateMachine("EXP-2024-001")

    # 尝试直接跳过 submitted 状态（非法操作）
    result = sm.transition_to(ExpenseStatus.APPROVED, "admin")

    if not result:
        print(f"状态转换失败，当前状态: {sm.get_status().value}")
        print(f"转换历史: {sm.get_history()}")

        # 输出调试报告
        print("\n=== 调试报告 ===")
        print(f"报销单ID: {sm.report_id}")
        print(f"当前状态: {sm.get_status().value}")
        print(f"尝试转换到: approved")
        print(f"失败原因: 非法状态转换（draft不能直接跳到approved）")
        print(f"建议: 需要先转换到submitted状态")