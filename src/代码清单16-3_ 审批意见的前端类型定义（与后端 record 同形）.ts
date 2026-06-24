// 与后端 ApprovalOpinion record 一一对应；fetch 后用此类型约束消费
interface ApprovalOpinion {
  summary: string;     // 一句话结论
  reasoning: string;   // 判断依据
  suggestion: string;  // 给审批人的可操作建议
}

// ApiResponse<T> 是项目统一的响应包装：{ success, data, error }
interface ApiResponse<T> {
  success: boolean;
  data: T | null;
  error: string | null;
}

async function fetchOpinion(expenseId: number): Promise<ApprovalOpinion | null> {
  const res = await fetch(`/api/expenses/${expenseId}/opinion`, { method: 'POST' });
  const body: ApiResponse<ApprovalOpinion> = await res.json();
  return body.success ? body.data : null;
}