// 摘自 ExpenseReportController.java + ExpenseService.java（审批状态机核心）
@PostMapping("/{id}/approve")
@Operation(summary = "审批报销单：SUBMITTED → APPROVED 或 REJECTED")
public ApiResponse<ExpenseReport> approve(@PathVariable Long id,
                                          @RequestBody ApprovalRequest request) {
    return ApiResponse.ok(service.approve(id, request));
}

// Service 层——金额阈值审批策略
public ExpenseReport approve(Long id, ApprovalRequest request) {
    ExpenseReport report = findOrThrow(id);
    if (report.getStatus() != ExpenseStatus.SUBMITTED) {
        throw new IllegalStateTransitionException(report.getStatus(), "approve");
    }
    if (request.approverId().equals(report.getApplicantId())) {
        throw new ValidationException("申请人不能审批自己的报销单");
    }
    // REJECTED 路径
    if (request.decision() == ApprovalDecision.REJECTED) {
        if (request.reason() == null || request.reason().isBlank()) {
            throw new ValidationException("拒绝必须填写理由");
        }
        recordApproval(report, request);
        report.setStatus(ExpenseStatus.REJECTED);
        return expenseRepo.save(report);
    }
    // APPROVED 路径——根据金额阈值决定是否需要两级审批
    boolean needsTwoLevels = report.getAmount().compareTo(THRESHOLD) >= 0;
    // ... 单级 / 两级审批分支略，完整逻辑见 ExpenseService.approve
}