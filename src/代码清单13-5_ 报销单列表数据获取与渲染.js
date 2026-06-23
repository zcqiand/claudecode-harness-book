// 获取报销单列表
async function fetchExpenseReports(params) {
    const queryString = new URLSearchParams(params).toString();
    const response = await fetch(`/api/v1/expense-reports?${queryString}`);
    if (!response.ok) {
        throw new Error('获取报销单列表失败');
    }
    return response.json();
}

// 渲染报销单列表
function renderExpenseReportList(data) {
    const container = document.querySelector('.expense-list');
    if (!container) return;
    
    if (!data.items || data.items.length === 0) {
        container.innerHTML = '<div class="empty-state">暂无报销单</div>';
        return;
    }
    
    const html = `
        <table class="expense-table">
            <thead>
                <tr>
                    <th>报销单编号</th>
                    <th>标题</th>
                    <th>金额</th>
                    <th>状态</th>
                    <th>提交时间</th>
                    <th>操作</th>
                </tr>
            </thead>
            <tbody>
                ${data.items.map(item => `
                    <tr data-id="${item.id}">
                        <td>${item.report_number}</td>
                        <td>${item.title}</td>
                        <td>¥${item.total_amount.toFixed(2)}</td>
                        <td>${getStatusLabel(item.status)}</td>
                        <td>${formatDate(item.submitted_at)}</td>
                        <td>
                            <button class="btn-view" data-id="${item.id}">查看</button>
                            ${item.status === 'draft' ? '<button class="btn-edit" data-id="${item.id}">编辑</button>' : ''}
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
        ${renderPagination(data.pagination)}
    `;
    
    container.innerHTML = html;
    
    // 绑定操作按钮事件
    container.querySelectorAll('.btn-view').forEach(btn => {
        btn.addEventListener('click', () => viewExpenseReport(btn.dataset.id));
    });
    container.querySelectorAll('.btn-edit').forEach(btn => {
        btn.addEventListener('click', () => editExpenseReport(btn.dataset.id));
    });
}

// 状态标签映射
function getStatusLabel(status) {
    const labels = {
        'draft': '<span class="status-draft">草稿</span>',
        'submitted': '<span class="status-submitted">审批中</span>',
        'approved': '<span class="status-approved">已通过</span>',
        'rejected': '<span class="status-rejected">已拒绝</span>'
    };
    return labels[status] || status;
}

// 日期格式化
function formatDate(dateStr) {
    if (!dateStr) return '-';
    const date = new Date(dateStr);
    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    });
}