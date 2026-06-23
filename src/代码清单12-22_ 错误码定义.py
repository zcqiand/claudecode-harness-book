class ErrorCode:
    # 客户端错误（4xx）
    MISSING_PARAMETER = ("MISSING_PARAMETER", "缺少必需参数")
    INVALID_PARAMETER = ("INVALID_PARAMETER", "参数格式错误")
    RESOURCE_NOT_FOUND = ("RESOURCE_NOT_FOUND", "资源不存在")
    INVALID_STATUS = ("INVALID_STATUS", "状态不允许此操作")
    
    # 服务器错误（5xx）
    DATABASE_ERROR = ("DATABASE_ERROR", "数据库错误")
    INTERNAL_ERROR = ("INTERNAL_ERROR", "服务器内部错误")

def make_error_response(error_code, detail=None):
    """构建标准化错误响应"""
    code, message = error_code
    return {
        "error": {
            "code": code,
            "message": message,
            "detail": detail
        }
    }