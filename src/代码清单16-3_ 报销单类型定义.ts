// Expense Report types for reimbursement system
interface ExpenseItem {
  category: '差旅' | '交通' | '餐饮' | '办公' | '通讯' | '其他';
  amount: number;
  date: string;  // YYYY-MM-DD
  description: string;
  hasReceipt: boolean;
}

interface ExpenseReport {
  id: string;           // 格式: EXP-YYYYMMDD-XXX
  submitter: string;
  department: string;
  amount: number;
  status: 'draft' | 'submitted' | 'approved' | 'rejected' | 'reimbursed';
  items: ExpenseItem[];
  submittedAt?: string;
}

interface QueryResult {
  expenseReport: ExpenseReport | null;
  status: 'found' | 'not_found' | 'error';
  message?: string;
}

// Query expense report by ID
function queryExpenseReport(id: string): QueryResult {
  // Implementation...
}