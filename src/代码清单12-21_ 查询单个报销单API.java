// 摘自 ExpenseReportController.java
@GetMapping("/{id}")
@Operation(summary = "按 ID 查报销单")
public ApiResponse<ExpenseReport> get(@PathVariable Long id) {
    ExpenseReport report = repository.findById(id)
            .orElseThrow(() -> new ExpenseNotFoundException(id));
    return ApiResponse.ok(report);
}

// 不存在时由 GlobalExceptionHandler 翻译为 404 + ApiResponse.error
// 响应体：{"success": false, "data": null, "error": {"code": "EXPENSE_NOT_FOUND", ...}}