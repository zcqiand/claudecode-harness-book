"""
外键约束错误排查脚本
模拟报销明细插入时的外键约束违反问题
"""
import logging
from typing import Optional

logger = logging.getLogger("expense_fk_debug")

class ForeignKeyError(Exception):
    """外键约束违反异常"""
    pass

def insert_expense_item_buggy(report_id: Optional[str], item_data: dict):
    """
    错误方式：直接插入明细，不检查报销单是否存在
    会触发数据库外键约束违反
    """
    if report_id is None:
        raise ForeignKeyError(
            f"外键约束违反: report_id为None，"
            f"明细无法关联到报销单"
        )

    # 模拟插入操作（实际会触发数据库外键约束）
    logger.info(f"插入报销明细: report_id={report_id}, data={item_data}")
    # 这里会抛出: IntegrityError: insert or update on table "expense_items"
    #                                     violates foreign key constraint "fk_report_id"
    raise ForeignKeyError(
        f"外键约束违反: report_id={report_id}在expense_reports表中不存在"
    )

def insert_expense_item_correct(report_id: str, item_data: dict, db_session):
    """
    正确方式：插入明细前先验证报销单存在
    """
    # 验证报销单存在
    report = db_session.get(report_id)

    if report is None:
        logger.error(f"插入失败: 报销单 {report_id} 不存在")
        raise ValueError(
            f"无法插入报销明细: 报销单 {report_id} 不存在。"
            f"请先创建报销单。"
        )

    # 验证报销单状态允许添加明细
    if report.status not in ("draft",):
        logger.error(
            f"插入失败: 报销单状态为 {report.status}，"
            f"只允许在draft状态下添加明细"
        )
        raise ValueError(
            f"无法插入报销明细: 报销单状态为 {report.status}。"
            f"请在draft状态下添加明细。"
        )

    # 插入明细
    logger.info(f"插入报销明细成功: report_id={report_id}, data={item_data}")
    return {"status": "success", "report_id": report_id, "item": item_data}

def debug_foreign_key_issue():
    """演示外键约束问题的排查过程"""
    logger.info("=" * 50)
    logger.info("排查：报销明细插入失败")
    logger.info("=" * 50)

    # 场景1：report_id为None
    try:
        insert_expense_item_buggy(None, {"amount": 100})
    except ForeignKeyError as e:
        logger.error(f"错误类型: {type(e).__name__}")
        logger.error(f"错误消息: {e}")
        logger.info("排查结论: report_id为None，无法关联到报销单")

    # 场景2：report_id不存在
    try:
        insert_expense_item_buggy("non-existent-id", {"amount": 100})
    except ForeignKeyError as e:
        logger.error(f"错误类型: {type(e).__name__}")
        logger.error(f"错误消息: {e}")
        logger.info("排查结论: report_id指向的报销单在数据库中不存在")

    # 正确修复后的代码
    class MockDB:
        def get(self, report_id):
            return None  # 模拟查询结果

    db = MockDB()
    try:
        insert_expense_item_correct("non-existent-id", {"amount": 100}, db)
    except ValueError as e:
        logger.info(f"正确处理: {e}")