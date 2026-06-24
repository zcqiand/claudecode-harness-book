// systemPrompt 里已内嵌 JSON Schema（代码清单 16-2）
// userPrompt 里已预加载报销单+审批记录上下文（代码清单 16-8）
ApprovalOpinion opinion = approvalOpinionService.generateAndSave(42L);
// 内部：一次 schema 约束的调用 + 验证循环（最多 3 次尝试）
// 成功 → 返回结构化 ApprovalOpinion 并落库
// 失败 → 抛 OpinionGenerationException，由全局异常处理翻译成 HTTP 409

// 外部调用方（Controller）只需一行：
//   return ApiResponse.ok(service.generateAndSave(id));
// 总计：1 次成功交互，约 2500 Token 消耗（极端情况下最多 3 次仍可控）