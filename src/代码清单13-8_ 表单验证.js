// 表单验证规则
const validationRules = {
    title: [
        { rule: 'required', message: '请输入报销标题' },
        { rule: 'maxLength', value: 200, message: '标题不能超过200个字符' }
    ],
    items: [
        { rule: 'required', message: '请至少添加一个明细项' },
        { rule: 'minItems', value: 1, message: '请至少添加一个明细项' }
    ],
    amount: [
        { rule: 'positive', message: '金额必须大于0' },
        { rule: 'maxDigits', value: 2, message: '金额最多保留两位小数' }
    ]
};

// 执行验证
function validateForm() {
    const errors = [];
    
    // 验证标题
    if (!formState.title || formState.title.trim() === '') {
        errors.push({ field: 'title', message: '请输入报销标题' });
    } else if (formState.title.length > 200) {
        errors.push({ field: 'title', message: '标题不能超过200个字符' });
    }
    
    // 验证明细项
    if (!formState.items || formState.items.length === 0) {
        errors.push({ field: 'items', message: '请至少添加一个明细项' });
    }
    
    // 验证每个明细项的金额
    formState.items.forEach((item, index) => {
        if (item.amount <= 0) {
            errors.push({ field: `items[${index}].amount`, message: '金额必须大于0' });
        }
        if (!Number.isFinite(item.amount) || item.amount.toString().split('.')[1]?.length > 2) {
            errors.push({ field: `items[${index}].amount`, message: '金额最多保留两位小数' });
        }
    });
    
    return {
        isValid: errors.length === 0,
        errors
    };
}

// 显示验证错误
function showValidationErrors(errors) {
    // 清除之前的错误
    document.querySelectorAll('.field-error').forEach(el => el.remove());
    document.querySelectorAll('.input-error').forEach(el => el.classList.remove('input-error'));
    
    errors.forEach(error => {
        const field = error.field;
        const message = error.message;
        
        // 高亮对应字段
        const fieldMap = {
            'title': '.form-title input',
            'items': '.expense-items'
        };
        
        const fieldEl = document.querySelector(fieldMap[field] || field);
        if (fieldEl) {
            fieldEl.classList.add('input-error');
            const errorEl = document.createElement('div');
            errorEl.className = 'field-error';
            errorEl.textContent = message;
            fieldEl.parentNode.appendChild(errorEl);
        }
    });
}