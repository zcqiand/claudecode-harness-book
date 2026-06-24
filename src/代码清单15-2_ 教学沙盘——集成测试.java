// 教学沙盘：仅演示模块协作测试（@SpringBootTest 拼装 Service+Repository），
// 真实测试见 ExpenseServiceTests——它就是这种写法的完整版（makeReport 直接造实体存库）。
@org.springframework.boot.test.context.SpringBootTest
class ExpenseFlowIntegrationTest {
    @org.springframework.beans.factory.annotation.Autowired
    com.zcqiand.expense.service.ExpenseService service;
    @org.springframework.beans.factory.annotation.Autowired
    com.zcqiand.expense.repository.ExpenseReportRepository expenseRepo;   // 直接注入 Repo 用来造数据

    @org.junit.jupiter.api.Test
    void submitThenApproveChangesStatus() {
        // 造一张报销单：与真实 ExpenseServiceTests.makeReport 一致，直接 new 实体存库
        var report = new com.zcqiand.expense.entity.ExpenseReport();
        report.setApplicantId(1L);
        report.setAmount(new java.math.BigDecimal("500.00"));
        report.setReason("打车去客户现场");
        report.setStatus(com.zcqiand.expense.entity.ExpenseStatus.DRAFT);
        var saved = expenseRepo.save(report);                                  // DRAFT 落库

        service.submit(saved.getId());                                          // DRAFT → SUBMITTED
        service.approve(saved.getId(), new com.zcqiand.expense.dto.ApprovalRequest(
                2L, com.zcqiand.expense.entity.ApprovalLevel.MANAGER,
                com.zcqiand.expense.entity.ApprovalDecision.APPROVED, null));   // SUBMITTED → APPROVED
    }
}
// 教学沙盘结束