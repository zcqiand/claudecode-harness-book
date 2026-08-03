public ApprovalOpinion generateAndSave(Long expenseId) {
    // 1. 取上下文：报销单 + 最近一条审批记录
    ExpenseReport report = expenseRepo.findById(expenseId)
            .orElseThrow(() -> new ExpenseNotFoundException(expenseId));
    List<ApprovalRecord> records =
            approvalRepo.findByExpenseIdOrderByCreatedAtAsc(expenseId);
    if (records.isEmpty()) {
        throw OpinionGenerationException.noApprovalRecord(expenseId);
    }
    ApprovalRecord latest = records.get(records.size() - 1);

    // 2. 构造首轮 user prompt（Schema 约束已在 SYSTEM_PROMPT 里）
    String userPrompt = buildUserPrompt(report, latest, null);

    // 3. 验证-修复循环：含首次共尝试 1 + MAX_REPAIR 次
    ApprovalOpinion opinion = null;
    String lastError = null;
    for (int attempt = 0; attempt <= MAX_REPAIR; attempt++) {
        String prompt = (attempt == 0)
                ? userPrompt
                : buildUserPrompt(report, latest, lastError);  // 把错误回喂

        String raw = modelClient.chat(SYSTEM_PROMPT, prompt);

        try {
            ApprovalOpinion candidate = parse(raw);   // 解析（含 extractJson 去围栏）
            if (candidate.isComplete()) {              // 语义验证：三字段非空
                opinion = candidate;
                break;                                  // 合规，跳出循环
            }
            lastError = "输出字段不完整（存在空字段）: " + raw;
        } catch (OpinionParseException ex) {
            lastError = "JSON 解析失败 (" + ex.getMessage() + "): " + raw;
        }
        // 到这里说明本轮不合规，循环继续进入下一轮重试
    }

    if (opinion == null) {
        // 超过修复上限仍不合规 → 抛业务异常，HTTP 层翻译成 409
        throw OpinionGenerationException.modelOutputInvalid(lastError);
    }

    // 4. 落库：序列化为 JSON 写入 ApprovalRecord.opinion
    // 真实源里 writeValueAsString 包在 try/catch 中——它抛 checked
    // JsonProcessingException，失败时抛 OpinionSerializationException（见源文件）。
    latest.setOpinion(objectMapper.writeValueAsString(opinion));
    approvalRepo.save(latest);
    return opinion;
}