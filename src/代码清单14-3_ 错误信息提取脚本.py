import traceback
import json
import sys
from datetime import datetime

def extract_error_analysis(exc_type, exc_value, exc_tb):
    """
    从Python异常中提取结构化分析报告
    用于向AI描述调试问题时提供完整的上下文
    """
    tb_lines = traceback.format_exception(exc_type, exc_value, exc_tb)

    analysis = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "exception_type": exc_type.__name__ if exc_type else "Unknown",
        "exception_message": str(exc_value),
        "traceback_lines": tb_lines,
        "key_frames": [],
        "source_location": None,
    }

    # 提取关键帧信息：只保留涉及报销系统的帧
    for line in traceback.format_tb(exc_tb):
        if "expense" in line.lower() or "api" in line.lower():
            analysis["key_frames"].append(line.strip())

    # 定位源代码位置
    for frame_summary in traceback.extract_tb(exc_tb):
        if "expense" in frame_summary.filename:
            analysis["source_location"] = {
                "file": frame_summary.filename,
                "line": frame_summary.lineno,
                "function": frame_summary.name,
            }
            break

    return analysis

def generate_debug_report(error_info, context=None):
    """
    生成完整的调试报告，用于向AI描述问题
    包含错误分析、业务上下文和建议的问题描述
    """
    report = {
        "title": "报销系统问题调试报告",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "error_analysis": error_info,
        "context": context or {},
        "ai_prompt_template": (
            "我遇到了一个报销系统的问题，请帮我分析：\n"
            "问题类型：{exception_type}\n"
            "错误消息：{exception_message}\n"
            "相关代码位置：{source_location}\n"
            "业务上下文：{context}\n"
            "请给出可能的原因和排查步骤。"
        )
    }
    return json.dumps(report, indent=2, ensure_ascii=False)

# 使用示例：捕获并分析一个除零错误
try:
    result = 1 / 0
except Exception:
    exc_type, exc_value, exc_tb = sys.exc_info()
    error_info = extract_error_analysis(exc_type, exc_value, exc_tb)
    report = generate_debug_report(
        error_info,
        context={
            "user_id": "user-001",
            "report_id": "EXP-2024-001",
            "operation": "计算报销单总金额"
        }
    )
    print(report)