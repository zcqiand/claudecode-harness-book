"""
Headless模式下的测试隔离
使用Mock模拟报销API外部依赖
"""

import pytest
from unittest.mock import Mock, patch
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class ExpenseItem:
    """报销明细"""
    category: str
    amount: float
    date: str
    description: str
    receipt: bool


@dataclass
class ExpenseReport:
    """报销单"""
    id: str
    submitter: str
    department: str
    items: List[ExpenseItem] = None
    status: str = "draft"
    
    def __post_init__(self):
        if self.items is None:
            self.items = []


class TestExpenseValidator:
    """报销单验证功能的Headless测试"""
    
    def test_expense_amount_format(self):
        """单元测试：报销单金额格式验证"""
        from expense import validate_amount
        assert validate_amount(100.0) == True
        assert validate_amount(0.01) == True
        assert validate_amount(0) == False
        assert validate_amount(-50.0) == False
    
    def test_receipt_count(self):
        """单元测试：发票张数验证"""
        from expense import validate_receipt_count
        report = ExpenseReport(
            id="EXP-001",
            submitter="张三",
            department="技术部",
            items=[
                ExpenseItem("差旅", 100.0, "2025-06-01", "出差", True),
                ExpenseItem("交通", 50.0, "2025-06-01", "打车", True),
                ExpenseItem("餐饮", 30.0, "2025-06-01", "餐饮", False),  # 无发票
            ]
        )
        # 有发票的张数
        receipt_count = sum(1 for item in report.items if item.receipt)
        assert receipt_count == 2
        assert validate_receipt_count(report) == True
    
    @patch('expense.database')  # Mock报销数据库依赖
    def test_with_mocked_api(self, mock_db):
        """集成测试：使用Mock模拟报销API"""
        mock_db.get_category_budget.return_value = {"差旅": 50000, "交通": 10000}
        
        from expense import check_budget_available
        result = check_budget_available("差旅", 10000)
        assert result == True
        
        result = check_budget_available("差旅", 60000)
        assert result == False
        
        mock_db.get_category_budget.assert_called_once()