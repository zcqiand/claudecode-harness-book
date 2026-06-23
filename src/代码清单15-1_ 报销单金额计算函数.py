"""
报销单金额计算函数
财务报销系统中核心的金额统计逻辑
"""

from dataclasses import dataclass
from typing import List, Dict


@dataclass
class ExpenseItem:
    """报销明细"""
    category: str  # 费用类别：差旅/交通/餐饮/办公/通讯/其他
    amount: float  # 金额
    date: str  # 日期 YYYY-MM-DD
    description: str  # 描述
    receipt: bool  # 是否有发票


def calculate_reimbursement_total(items: List[ExpenseItem]) -> dict:
    """
    计算报销单总金额和按类别统计
    
    Args:
        items: 报销明细列表
        
    Returns:
        {'total_amount': float, 'category_summary': dict}
    """
    if not items:
        return {'total_amount': 0.0, 'category_summary': {}}
    
    total_amount = 0.0
    category_summary: Dict[str, float] = {}
    
    for item in items:
        # 过滤无效金额（必须 > 0）
        if item.amount > 0:
            total_amount += item.amount
            category_summary[item.category] = category_summary.get(item.category, 0) + item.amount
    
    return {
        'total_amount': total_amount,
        'category_summary': category_summary
    }


def test_calculate_reimbursement_total():
    """单元测试：报销单金额计算"""
    
    # 测试用例1：正常计算
    items = [
        ExpenseItem(category="差旅", amount=500.0, date="2025-06-01", description="北京出差", receipt=True),
        ExpenseItem(category="餐饮", amount=150.0, date="2025-06-01", description="客户宴请", receipt=True),
        ExpenseItem(category="交通", amount=80.0, date="2025-06-02", description="出租车费", receipt=True),
    ]
    result = calculate_reimbursement_total(items)
    assert result['total_amount'] == 730.0, f"期望金额730，实际{result['total_amount']}"
    assert result['category_summary']['差旅'] == 500.0
    assert result['category_summary']['餐饮'] == 150.0
    
    # 测试用例2：空列表返回0
    result = calculate_reimbursement_total([])
    assert result['total_amount'] == 0.0
    assert result['category_summary'] == {}
    
    # 测试用例3：含无效金额过滤
    items = [
        ExpenseItem(category="差旅", amount=1000.0, date="2025-06-01", description="正常报销", receipt=True),
        ExpenseItem(category="其他", amount=-50.0, date="2025-06-01", description="无效金额", receipt=False),
        ExpenseItem(category="交通", amount=0.0, date="2025-06-02", description="零金额", receipt=True),
    ]
    result = calculate_reimbursement_total(items)
    assert result['total_amount'] == 1000.0, "负数和零金额应被过滤"
    
    print("[测试通过] calculate_reimbursement_total 单元测试全部通过")


if __name__ == "__main__":
    test_calculate_reimbursement_total()