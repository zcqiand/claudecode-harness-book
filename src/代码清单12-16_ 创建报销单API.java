// 摘自 code/expense-reimbursement/backend/src/main/java/com/zcqiand/expense/controller/ExpenseReportController.java
@PostMapping
@Operation(summary = "创建报销单（DRAFT 状态）")
public ApiResponse<ExpenseReport> create(@RequestBody CreateExpenseRequest request) {
    ExpenseReport report = new ExpenseReport();
    report.setApplicantId(request.applicantId());
    report.setAmount(request.amount());
    report.setReason(request.reason());
    // status 由 @PrePersist 默认设为 DRAFT
    return ApiResponse.ok(repository.save(report));
}

// 请求体 DTO——Java record，自动 immutable + equals + toString
public record CreateExpenseRequest(Long applicantId, BigDecimal amount, String reason) {
}