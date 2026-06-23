"""
集成测试示例
验证报销单系统与审批流的协作
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class ExpenseItem:
    """报销明细"""
    category: str  # 费用类别：差旅/交通/餐饮/办公/通讯/其他
    amount: float  # 金额
    date: str  # 日期 YYYY-MM-DD
    description: str  # 描述
    receipt: bool  # 是否有发票


@dataclass
class ExpenseCategory:
    """费用类别"""
    category_id: str
    name: str
    budget_limit: float


@dataclass
class ExpenseReport:
    """报销单"""
    id: str
    submitter: str
    department: str
    items: List[ExpenseItem] = field(default_factory=list)
    status: str = "draft"  # draft/submitted/approved/rejected/reimbursed
    submitted_at: Optional[str] = None
    
    @property
    def total_amount(self) -> float:
        return sum(item.amount for item in self.items)


class ExpenseDatabase:
    """报销数据库（模拟）"""
    
    def __init__(self):
        self.categories = {
            "差旅": ExpenseCategory("差旅", "差旅费", 50000),
            "交通": ExpenseCategory("交通", "交通费", 10000),
            "餐饮": ExpenseCategory("餐饮", "餐饮费", 5000),
            "办公": ExpenseCategory("办公", "办公费", 5000),
            "通讯": ExpenseCategory("通讯", "通讯费", 2000),
            "其他": ExpenseCategory("其他", "其他费用", 3000),
        }
    
    def get_category(self, category: str) -> Optional[ExpenseCategory]:
        return self.categories.get(category)
    
    def is_category_valid(self, category: str) -> bool:
        return category in self.categories


class ApprovalFlow:
    """审批流系统"""
    
    def __init__(self, db: ExpenseDatabase):
        self.db = db
    
    def submit(self, report: ExpenseReport) -> bool:
        """提交报销单"""
        # 检查金额是否有效
        if report.total_amount <= 0:
            return False
        
        # 检查所有类别是否有效
        for item in report.items:
            if not self.db.is_category_valid(item.category):
                return False
            if item.amount <= 0:
                return False
        
        report.status = "submitted"
        report.submitted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return True
    
    def approve(self, report: ExpenseReport) -> bool:
        """审批通过"""
        if report.status != "submitted":
            return False
        report.status = "approved"
        return True
    
    def reject(self, report: ExpenseReport, reason: str) -> bool:
        """审批拒绝"""
        if report.status != "submitted":
            return False
        report.status = "rejected"
        return True


def test_expense_approval_integration():
    """集成测试：报销单与审批流协作"""
    
    # 初始化
    db = ExpenseDatabase()
    approval_flow = ApprovalFlow(db)
    
    # 测试用例1：正常提交流程
    report = ExpenseReport(
        id="EXP-20250615-001",
        submitter="张三",
        department="技术部",
        items=[
            ExpenseItem(category="差旅", amount=1500.0, date="2025-06-10", description="北京出差", receipt=True),
            ExpenseItem(category="交通", amount=200.0, date="2025-06-10", description="出租车费", receipt=True),
        ]
    )
    assert approval_flow.submit(report) == True
    assert report.status == "submitted"
    assert report.submitted_at is not None
    assert report.total_amount == 1700.0
    
    # 审批通过
    assert approval_flow.approve(report) == True
    assert report.status == "approved"
    
    # 测试用例2：金额不足时提交失败
    report2 = ExpenseReport(
        id="EXP-20250615-002",
        submitter="李四",
        department="市场部",
        items=[
            ExpenseItem(category="餐饮", amount=0.0, date="2025-06-10", description="无效金额", receipt=True),
        ]
    )
    assert approval_flow.submit(report2) == False
    assert report2.status == "draft"
    
    # 测试用例3：无效类别失败
    report3 = ExpenseReport(
        id="EXP-20250615-003",
        submitter="王五",
        department="财务部",
        items=[
            ExpenseItem(category="无效类别", amount=100.0, date="2025-06-10", description="未知类别", receipt=True),
        ]
    )
    assert approval_flow.submit(report3) == False
    assert report3.status == "draft"
    
    print("[测试通过] 报销单与审批流集成测试全部通过")


if __name__ == "__main__":
    test_expense_approval_integration()