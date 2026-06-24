// 摘自 code/expense-reimbursement/backend/src/main/java/com/zcqiand/expense/exception/
// 错误码体系用 BusinessException 基类 + 子类封装，httpStatus 字段告诉
// GlobalExceptionHandler 应该返回什么状态码

public abstract class BusinessException extends RuntimeException {
    private final int httpStatus;
    private final String code;
    // ...
}

// 三个具体子类对应三种错误场景：
public class ExpenseNotFoundException          extends BusinessException { /* 404 EXPENSE_NOT_FOUND */ }
public class IllegalStateTransitionException   extends BusinessException { /* 409 ILLEGAL_STATE_TRANSITION */ }
public class ValidationException               extends BusinessException { /* 400 VALIDATION_FAILED */ }

// 全局异常翻译：@RestControllerAdvice 一次性兜底
@ExceptionHandler(BusinessException.class)
public ResponseEntity<ApiResponse<Void>> handleBusiness(BusinessException ex) {
    return ResponseEntity.status(ex.getHttpStatus())
            .body(ApiResponse.error(ex.getCode(), ex.getMessage()));
}