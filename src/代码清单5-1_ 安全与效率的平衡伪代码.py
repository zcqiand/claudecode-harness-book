# 安全优先的决策逻辑
def should_allow_operation(operation, context):
    # 1. 检查是否为危险操作
    if is_dangerous(operation):
        # 危险操作需要显式授权
        return require_explicit_permission(operation)
    
    # 2. 检查是否在信任范围内
    if within_trusted_scope(operation, context):
        return allow_with_logging(operation)
    
    # 3. 标准操作,正常执行
    return allow(operation)