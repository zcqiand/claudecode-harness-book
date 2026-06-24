// 调试循环不是写 Python DebugLoop 类——是 Claude Code 的 Plan Mode + 测试循环。
// 在 Claude Code 里走假设→验证→定位→修复的真实流程：
//
// 假设：'approve 一张大额报销单(amount≥1000)，FINANCE_DIRECTOR 审批后状态为什么没进 APPROVED？'
//   ↓ Plan Mode 让 Claude 只读探索 ExpenseService.java 与测试
// 验证：跑 ExpenseServiceTests.approveLargeAmountSkipsManagerThrows 看是否复现
//   ↓ mvn -Dtest=ExpenseServiceTests test
// 定位：Claude 指出金额≥1000 必须先有 MANAGER 批准(managerApprovals==0 时抛 ValidationException)，
//   ↓   这是设计内的两级审批规则，不是 bug——帮读者确认"预期行为"而非"找错"
// 修复：若业务确实想允许 FINANCE_DIRECTOR 直批大额，改阈值规则 + 补测试；否则这是正常拦截
//
// 整个循环里你写的"代码"只有测试用例——其余都是 Claude Code 的真实机制。