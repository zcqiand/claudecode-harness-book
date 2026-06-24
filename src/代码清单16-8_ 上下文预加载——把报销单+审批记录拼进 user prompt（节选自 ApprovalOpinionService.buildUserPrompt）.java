private String buildUserPrompt(ExpenseReport report, ApprovalRecord latest,
                               String repairHint) {
    StringBuilder sb = new StringBuilder();
    sb.append("报销单信息：\n");
    sb.append("- 报销单 ID: ").append(report.getId()).append('\n');
    sb.append("- 申请人 ID: ").append(report.getApplicantId()).append('\n');
    sb.append("- 金额: ").append(report.getAmount()).append('\n');
    sb.append("- 事由: ").append(report.getReason() == null ? "(无)" : report.getReason()).append('\n');
    sb.append("- 当前状态: ").append(report.getStatus()).append('\n');
    sb.append("\n最新审批记录：\n");
    sb.append("- 审批人 ID: ").append(latest.getApproverId()).append('\n');
    sb.append("- 审批级别: ").append(latest.getLevel()).append('\n');
    sb.append("- 审批决定: ").append(latest.getDecision()).append('\n');
    sb.append("- 审批理由: ").append(latest.getReason() == null ? "(无)" : latest.getReason()).append('\n');

    if (repairHint != null) {
        // 16.6 节的修复循环会走到这里：把上一轮的错误回喂给模型
        sb.append("\n【上一轮输出错误】").append(repairHint).append('\n');
        sb.append("请严格按 JSON Schema 重新输出，不要重复错误。\n");
    } else {
        sb.append("\n请按系统提示中的 JSON Schema 输出审批意见。\n");
    }
    return sb.toString();
}