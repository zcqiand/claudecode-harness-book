// 摘自 code/expense-reimbursement/backend/src/main/java/com/zcqiand/expense/controller/ExpenseReportController.java
@PostMapping("/{id}/submit")
@Operation(summary = "提交报销单：DRAFT → SUBMITTED")
public ApiResponse<ExpenseReport> submit(@PathVariable Long id) {
    return ApiResponse.ok(service.submit(id));
}

// Service 层状态机迁移（ExpenseService.java）
public ExpenseReport submit(Long id) {
    ExpenseReport report = findOrThrow(id);
    if (report.getStatus() != ExpenseStatus.DRAFT) {
        throw new IllegalStateTransitionException(report.getStatus(), "submit");
    }
    report.setStatus(ExpenseStatus.SUBMITTED);
    return expenseRepo.save(report);
}