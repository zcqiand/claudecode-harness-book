// 表单状态
const formState = {
    title: '',
    items: [],
    totalAmount: 0,
    isDirty: false,
    isSubmitting: false
};

// 费用类别选项
const expenseCategories = [
    { value: 'travel', label: '差旅' },
    { value: 'transport', label: '交通' },
    { value: 'meal', label: '餐饮' },
    { value: 'office', label: '办公' },
    { value: 'other', label: '其他' }
];

// 添加明细项
function addExpenseItem(item) {
    formState.items.push({
        id: generateUUID(),
        category: item.category,
        description: item.description || '',
        amount: item.amount,
        expenseDate: item.expense_date,
        receiptUrl: item.receipt_url || ''
    });
    formState.isDirty = true;
    updateTotalAmount();
    renderExpenseItems();
}

// 删除明细项
function removeExpenseItem(itemId) {
    const index = formState.items.findIndex(item => item.id === itemId);
    if (index > -1) {
        formState.items.splice(index, 1);
        formState.isDirty = true;
        updateTotalAmount();
        renderExpenseItems();
    }
}

// 更新总金额
function updateTotalAmount() {
    formState.totalAmount = formState.items.reduce((sum, item) => sum + item.amount, 0);
    renderTotalAmount();
}

// 生成UUID
function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
        const r = Math.random() * 16 | 0;
        const v = c === 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}