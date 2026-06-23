// 打开审批对话框
async function openApprovalDialog(reportId) {
    // 获取报销单详情
    const response = await fetch(`/api/v1/expense-reports/${reportId}`);
    if (!response.ok) {
        showError('获取报销单详情失败');
        return;
    }
    
    const report = await response.json();
    
    // 渲染对话框
    const dialog = document.createElement('div');
    dialog.className = 'modal-overlay';
    dialog.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>审批报销单</h3>
                <button class="modal-close">&times;</button>
            </div>
            <div class="modal-body">
                <div class="report-info">
                    <div class="info-row">
                        <label>报销单编号：</label>
                        <span>${report.report_number}</span>
                    </div>
                    <div class="info-row">
                        <label>申请人：</label>
                        <span>${report.submitter.username}</span>
                    </div>
                    <div class="info-row">
                        <label>报销标题：</label>
                        <span>${report.title}</span>
                    </div>
                    <div class="info-row">
                        <label>总金额：</label>
                        <span class="amount">¥${report.total_amount.toFixed(2)}</span>
                    </div>
                </div>
                
                <div class="expense-items">
                    <h4>报销明细</h4>
                    <table class="items-table">
                        <thead>
                            <tr>
                                <th>类别</th>
                                <th>描述</th>
                                <th>金额</th>
                                <th>日期</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${report.items.map(item => `
                                <tr>
                                    <td>${getCategoryLabel(item.category)}</td>
                                    <td>${item.description}</td>
                                    <td>¥${item.amount.toFixed(2)}</td>
                                    <td>${item.expense_date}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
                
                <div class="approval-form">
                    <label>审批意见（可选）：</label>
                    <textarea class="approval-comment" placeholder="请输入审批意见"></textarea>
                </div>
            </div>
            <div class="modal-footer">
                <button class="btn-approve" data-id="${report.id}">通过</button>
                <button class="btn-reject" data-id="${report.id}">拒绝</button>
                <button class="btn-cancel">取消</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(dialog);
    
    // 绑定对话框事件
    bindDialogEvents(dialog, report.id);
}

// 绑定对话框事件
function bindDialogEvents(dialog, reportId) {
    // 关闭按钮
    dialog.querySelector('.modal-close').addEventListener('click', () => {
        dialog.remove();
    });
    
    // 取消按钮
    dialog.querySelector('.btn-cancel').addEventListener('click', () => {
        dialog.remove();
    });
    
    // 通过按钮
    dialog.querySelector('.btn-approve').addEventListener('click', () => {
        submitApproval(reportId, 'approve');
        dialog.remove();
    });
    
    // 拒绝按钮
    dialog.querySelector('.btn-reject').addEventListener('click', () => {
        submitApproval(reportId, 'reject');
        dialog.remove();
    });
    
    // 点击遮罩关闭
    dialog.addEventListener('click', (e) => {
        if (e.target === dialog) {
            dialog.remove();
        }
    });
}

// 提交审批
async function submitApproval(reportId, action) {
    const dialog = document.querySelector('.modal-overlay');
    const comment = dialog.querySelector('.approval-comment').value;
    
    try {
        const response = await fetch(`/api/v1/expense-reports/${reportId}/${action}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                approver_id: getCurrentUserId(),
                comment: comment
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error?.message || '审批失败');
        }
        
        showSuccess(`报销单已${action === 'approve' ? '通过' : '拒绝'}`);
        
        // 刷新待审批列表
        refreshPendingApprovals();
        
    } catch (error) {
        showError(error.message);
    }
}