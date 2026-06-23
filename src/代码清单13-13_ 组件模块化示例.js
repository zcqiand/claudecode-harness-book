// 统计卡片组件
const StatisticsCard = {
    // 组件状态
    state: {
        draft: 0,
        submitted: 0,
        approved: 0,
        rejected: 0
    },
    
    // 初始化组件
    init() {
        this.cacheElements();
        this.bindEvents();
        this.fetchData();
    },
    
    // 缓存DOM元素
    cacheElements() {
        this.container = document.querySelector('.statistics-cards');
    },
    
    // 绑定事件
    bindEvents() {
        this.container?.querySelectorAll('.stat-card').forEach(card => {
            card.addEventListener('click', this.handleCardClick.bind(this));
        });
    },
    
    // 获取数据
    async fetchData() {
        try {
            const data = await fetchStatistics(getCurrentUserId());
            this.updateState(data);
        } catch (error) {
            console.error('获取统计数据失败:', error);
        }
    },
    
    // 更新状态并渲染
    updateState(data) {
        this.state = { ...data };
        this.render();
    },
    
    // 渲染组件
    render() {
        if (!this.container) return;
        // 渲染逻辑...
    },
    
    // 处理卡片点击
    handleCardClick(event) {
        const card = event.currentTarget;
        const status = card.dataset.status;
        navigateToList(status);
    }
};

// 初始化组件
StatisticsCard.init();