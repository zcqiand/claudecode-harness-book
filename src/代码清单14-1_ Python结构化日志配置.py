import logging
import json
import sys
from datetime import datetime

class JSONFormatter(logging.Formatter):
    """
    结构化日志格式化器，输出JSON格式日志
    每条日志包含时间戳、级别、模块、函数、行号、消息和上下文字段
    便于AI解析和检索
    """
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "message": record.getMessage(),
        }
        # 注入上下文字段
        if hasattr(record, "user_id"):
            log_data["context"] = {
                "user_id": record.user_id,
                "request_id": getattr(record, "request_id", None),
            }
        if hasattr(record, "report_id"):
            log_data["context"] = log_data.get("context", {})
            log_data["context"]["report_id"] = record.report_id
        # 附加异常堆栈
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_data, ensure_ascii=False)

def setup_logger(name, level=logging.INFO):
    """
    配置报销系统日志器
    返回配置好的logger实例
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    # 避免重复添加handler
    if logger.handlers:
        return logger
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)
    return logger

# 使用示例：创建报销系统日志器
expense_logger = setup_logger("expense_system", logging.INFO)

# 记录一条带完整上下文的INFO日志
expense_logger.info(
    "报销单创建成功",
    extra={
        "user_id": "user-001",
        "request_id": "req-abc-123",
        "report_id": "EXP-2024-001"
    }
)

# 记录一条ERROR日志
try:
    raise ValueError("金额不能为负数")
except ValueError as e:
    expense_logger.error(
        f"报销单创建失败: {e}",
        extra={
            "user_id": "user-002",
            "request_id": "req-def-456",
            "report_id": "EXP-2024-002"
        }
    )