CREATE TABLE approval_records (
    id VARCHAR(36) PRIMARY KEY,           -- UUID主键
    report_id VARCHAR(36) NOT NULL,      -- 所属报销单ID（外键指向expense_reports.id）
    approver_id VARCHAR(36) NOT NULL,     -- 审批人ID（外键指向users.id）
    action VARCHAR(20) NOT NULL,         -- 审批动作：approve/reject
    comment VARCHAR(500),                -- 审批意见
    node_order INT NOT NULL DEFAULT 1,  -- 审批节点顺序
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (report_id) REFERENCES expense_reports(id) ON DELETE CASCADE,
    FOREIGN KEY (approver_id) REFERENCES users(id)
);