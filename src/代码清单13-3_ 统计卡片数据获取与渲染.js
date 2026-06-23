// 获取统计数据
async function fetchStatistics(userId) {
    const response = await fetch(`/api/v1/expense-reports/stats?user_id=${userId}`);
    if (!response.ok) {
        throw new Error('获取统计数据失败');
    }
    return response.json();
}

// 渲染统计卡片
function renderStatisticsCards(stats) {
    const container = document.querySelector('.statistics-cards');
    if (!container) return;
    
    const cards = [
        { label: '待提交', value: stats.draft, status: 'draft', color: '#faad14' },
        { label: '审批中', value: stats.submitted, status: 'submitted', color: '#1890ff' },
        { label: '已通过', value: stats.approved, status: 'approved', color: '#52c41a' },
        { label: '已拒绝', value: stats.rejected, status: 'rejected', color: '#f5222d' }
    ];
    
    container.innerHTML = cards.map(card => `
        <div class="stat-card" data-status="${card.status}">
            <div class="stat-value" style="color: ${card.color}">${card.value}</div>
            <div class="stat-label">${card.label}</div>
        </div>
    `).join('');
    
    // 绑定点击事件
    container.querySelectorAll('.stat-card').forEach(card => {
        card.addEventListener('click', () => {
            const status = card.dataset.status;
            navigateToList(status);
        });
    });
}