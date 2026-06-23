from typing import List, Dict, Any, Callable
import time

class BatchCostCalculator:
    """批量处理成本计算器"""
    
    # 标准API价格（美元/百万Token）
    STANDARD_PRICES = {
        "input": 3.0,
        "output": 15.0
    }
    
    # Batch API价格（美元/百万Token）
    BATCH_PRICES = {
        "input": 1.5,  # 50%折扣
        "output": 7.5  # 50%折扣
    }
    
    @staticmethod
    def calculate_single_cost(
        input_tokens: int,
        output_tokens: int,
        use_batch: bool = False
    ) -> float:
        """计算单次调用的成本"""
        prices = BatchCostCalculator.BATCH_PRICES if use_batch else BatchCostCalculator.STANDARD_PRICES
        input_cost = (input_tokens / 1_000_000) * prices["input"]
        output_cost = (output_tokens / 1_000_000) * prices["output"]
        return input_cost + output_cost
    
    @staticmethod
    def calculate_batch_cost(
        tasks: List[Dict[str, Any]],
        use_batch: bool = True
    ) -> Dict[str, float]:
        """计算批量任务的总成本"""
        total_input = sum(t.get("input_tokens", 0) for t in tasks)
        total_output = sum(t.get("output_tokens", 0) for t in tasks)
        
        prices = BatchCostCalculator.BATCH_PRICES if use_batch else BatchCostCalculator.STANDARD_PRICES
        
        # 标准方式成本
        standard_input_cost = (total_input / 1_000_000) * BatchCostCalculator.STANDARD_PRICES["input"]
        standard_output_cost = (total_output / 1_000_000) * BatchCostCalculator.STANDARD_PRICES["output"]
        standard_total = standard_input_cost + standard_output_cost
        
        # 批量方式成本
        batch_input_cost = (total_input / 1_000_000) * prices["input"]
        batch_output_cost = (total_output / 1_000_000) * prices["output"]
        batch_total = batch_input_cost + batch_output_cost
        
        return {
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "standard_cost": standard_total,
            "batch_cost": batch_total,
            "savings": standard_total - batch_total,
            "savings_percentage": ((standard_total - batch_total) / standard_total * 100) if standard_total > 0 else 0
        }

# 使用示例：代码审查批量处理
code_review_tasks = [
    {"file": "user_service.py", "input_tokens": 8000, "output_tokens": 500},
    {"file": "order_service.py", "input_tokens": 12000, "output_tokens": 800},
    {"file": "payment_service.py", "input_tokens": 15000, "output_tokens": 1200},
    {"file": "notification_service.py", "input_tokens": 6000, "output_tokens": 400},
    {"file": "analytics_service.py", "input_tokens": 9000, "output_tokens": 600},
]

cost_analysis = BatchCostCalculator.calculate_batch_cost(code_review_tasks)

print("=== 批量代码审查成本分析 ===")
print(f"总输入Token: {cost_analysis['total_input_tokens']:,}")
print(f"总输出Token: {cost_analysis['total_output_tokens']:,}")
print(f"标准方式成本: ${cost_analysis['standard_cost']:.4f}")
print(f"批量方式成本: ${cost_analysis['batch_cost']:.4f}")
print(f"节省费用: ${cost_analysis['savings']:.4f} ({cost_analysis['savings_percentage']:.1f}%)")