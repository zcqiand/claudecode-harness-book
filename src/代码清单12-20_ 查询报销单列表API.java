// 摘自 ExpenseReportController.java
@GetMapping
@Operation(summary = "列出所有报销单")
public ApiResponse<List<ExpenseReport>> list() {
    return ApiResponse.ok(repository.findAll());
}

// Repository 层——Spring Data JPA 自动生成实现，无需写 SQL
public interface ExpenseReportRepository extends JpaRepository<ExpenseReport, Long> {
    List<ExpenseReport> findByStatus(ExpenseStatus status);  // 按状态过滤
}