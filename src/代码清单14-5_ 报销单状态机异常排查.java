// 状态机异常排查——在 ExpenseServiceTests 里加复现测试，让 JUnit 帮你定位
// 摘自 code/expense-reimbursement/backend/src/test/java/com/zcqiand/expense/service/ExpenseServiceTests.java
@Test
@DisplayName("approve 大额: 跳过 MANAGER 直接 FINANCE_DIRECTOR 报 400")
void approveLargeAmountSkipsManagerThrows() {
    ExpenseReport saved = makeReport(new BigDecimal("3000.00"), ExpenseStatus.SUBMITTED);
    assertThrows(ValidationException.class, () -> service.approve(saved.getId(),
            new ApprovalRequest(3L, ApprovalLevel.FINANCE_DIRECTOR,
                    ApprovalDecision.APPROVED, null)));
}
// 测试失败时 JUnit 给出的 expected vs actual 就是定位信息——
// 不需要写脚本扫日志。