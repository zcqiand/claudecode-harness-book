"""
条件调用示例
演示根据状态选择执行路径
"""

from enum import Enum


class ErrorType(Enum):
    """错误类型枚举"""
    NETWORK = "network"
    AUTH = "auth"
    VALIDATION = "validation"
    UNKNOWN = "unknown"


def conditional_tool_chaining():
    """条件调用示例：智能错误恢复"""
    print("=== 条件调用示例：智能错误恢复 ===")

    def diagnose_error(error_code: int) -> ErrorType:
        """诊断错误类型"""
        if error_code == 401 or error_code == 403:
            return ErrorType.AUTH
        elif error_code == 500 or error_code == 502 or error_code == 503:
            return ErrorType.NETWORK
        elif error_code == 400:
            return ErrorType.VALIDATION
        else:
            return ErrorType.UNKNOWN

    def handle_network_error() -> dict:
        """处理网络错误"""
        print("  [策略] 网络错误：等待后重试")
        return {"retry": True, "wait_seconds": 5}

    def handle_auth_error() -> dict:
        """处理认证错误"""
        print("  [策略] 认证错误：刷新Token后重试")
        return {"refresh_token": True}

    def handle_validation_error(error_detail: str) -> dict:
        """处理验证错误"""
        print(f"  [策略] 验证错误：修复输入 - {error_detail}")
        return {"fix_input": True, "detail": error_detail}

    def handle_unknown_error() -> dict:
        """处理未知错误"""
        print("  [策略] 未知错误：记录日志并上报")
        return {"log_and_report": True}

    error_code = 500
    print(f"\n检测到错误代码: {error_code}")
    error_type = diagnose_error(error_code)
    print(f"诊断结果: {error_type.value}")

    if error_type == ErrorType.NETWORK:
        result = handle_network_error()
    elif error_type == ErrorType.AUTH:
        result = handle_auth_error()
    elif error_type == ErrorType.VALIDATION:
        result = handle_validation_error("缺少必填字段email")
    else:
        result = handle_unknown_error()

    print(f"\n处理结果: {result}")
    return result


result = conditional_tool_chaining()