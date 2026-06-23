"""
浮点数金额精度问题排查
报销系统中金额必须精确到分，使用浮点数会导致精度丢失
"""
from decimal import Decimal, ROUND_HALF_UP
import logging

logger = logging.getLogger("expense_precision")

def calculate_total_with_float(items: list) -> float:
    """
    错误方式：使用浮点数计算金额
    会导致精度丢失
    """
    total = 0.0
    for item in items:
        total += item["amount"]  # float累加，精度丢失
    return total

def calculate_total_with_decimal(items: list) -> Decimal:
    """
    正确方式：使用Decimal计算金额
    保持精度
    """
    total = Decimal("0.00")
    for item in items:
        amount = Decimal(str(item["amount"]))
        total += amount
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def debug_amount_precision():
    """演示金额精度问题及修复"""
    items = [
        {"description": "交通费", "amount": 12.50},
        {"description": "餐饮费", "amount": 45.30},
        {"description": "办公用品", "amount": 8.95},
    ]

    # 错误方式的结果
    float_result = calculate_total_with_float(items)
    logger.error(f"浮点数计算结果: {float_result}")  # 可能是 66.74999999999999

    # 正确方式的结果
    decimal_result = calculate_total_with_decimal(items)
    logger.info(f"Decimal计算结果: {decimal_result}")  # 66.75

    # 精度差异对比
    diff = Decimal(str(float_result)) - decimal_result
    if diff != Decimal("0.00"):
        logger.error(f"精度差异: {diff} 元")
        logger.error("建议：改用Decimal进行金额计算")

    return float_result, decimal_result