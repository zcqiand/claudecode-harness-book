// 金额精度问题——CLAUDE.md 强制 BigDecimal，禁止 double/float
// 教学示例：建议作为回归测试补到 ExpenseServiceTests
@Column(nullable = false, precision = 12, scale = 2)
private BigDecimal amount;          // NUMERIC(12,2)，绝对不用 double

// 排查精度 bug 的方式：在 ExpenseServiceTests 里断言精确值
@Test
@DisplayName("金额计算不丢精度")
void amountPrecisionShouldBePreserved() {
    ExpenseReport r = makeReport(new BigDecimal("0.10").add(new BigDecimal("0.20")), ExpenseStatus.DRAFT);
    assertEquals(new BigDecimal("0.30"), r.getAmount());  // double 会得 0.30000000000000004
}