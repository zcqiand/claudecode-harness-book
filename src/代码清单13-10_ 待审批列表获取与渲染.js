// 获取待审批列表
async function fetchPendingApprovals(approverId) {
    const response = await fetch(`/api/v1/expense-reports?status=submitted&approver_id=${approverId}`);
    if (!response.ok) {
        throw new Error('获取待审批列表失败');
    }
    return response.json();
}

// 渲染待审批列表
function renderPendingApprovals(data) {
    const container = document.querySelector('.pending-approvals');
    if (!container) return;
    
    if (!data.items || data.items.length === 0) {
        container.innerHTML = '<div class="empty-state">暂无待审批报销单</div>';
        return;
    }
    
    const html = `
        <div class="approval-list">
            ${data.items.map(item => `
                <div class="approval-card" data-id="${item.id}">
                    <div class="approval-header">
                        <span class="report-number">${item.report_number}</span>
                        <span class="submitter">${item.submitter.username}</span>
                    </div>
                    <div class="approval-title">${item.title}</div>
                    <div class="approval-amount">¥${item.total_amount.toFixed(2)}</div>
                    <div class="approval-actions">
                        <button class="btn-review" data-id="${item.id}">审批</button>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
    
    container.innerHTML = html;
    
    // 绑定审批按钮事件
    container.querySelectorAll('.btn-review').forEach(btn => {
        btn.addEventListener('click', () => openApprovalDialog(btn.dataset.id));
    });
}