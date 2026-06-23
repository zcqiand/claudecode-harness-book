// 提交表单
async function submitExpenseReport() {
    // 验证表单
    const validation = validateForm();
    if (!validation.isValid) {
        showValidationErrors(validation.errors);
        return { success: false, errors: validation.errors };
    }
    
    // 设置提交状态
    formState.isSubmitting = true;
    updateSubmitButtonState();
    
    try {
        const response = await fetch('/api/v1/expense-reports', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: formState.title,
                items: formState.items.map(item => ({
                    category: item.category,
                    description: item.description,
                    amount: item.amount,
                    expense_date: item.expenseDate,
                    receipt_url: item.receiptUrl
                }))
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error?.message || '提交失败');
        }
        
        const result = await response.json();
        
        // 重置表单状态
        resetFormState();
        
        return { success: true, data: result };
        
    } catch (error) {
        return { success: false, error: error.message };
    } finally {
        formState.isSubmitting = false;
        updateSubmitButtonState();
    }
}

// 更新提交按钮状态
function updateSubmitButtonState() {
    const submitBtn = document.querySelector('.btn-submit');
    if (!submitBtn) return;
    
    if (formState.isSubmitting) {
        submitBtn.disabled = true;
        submitBtn.textContent = '提交中...';
    } else {
        submitBtn.disabled = false;
        submitBtn.textContent = '提交报销单';
    }
}

// 重置表单状态
function resetFormState() {
    formState.title = '';
    formState.items = [];
    formState.totalAmount = 0;
    formState.isDirty = false;
    formState.isSubmitting = false;
}