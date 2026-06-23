CREATE TABLE expense_reports (
    id VARCHAR(36) PRIMARY KEY,           -- UUID主键
    report_number VARCHAR(50) NOT NULL UNIQUE,  -- 报销单编号，如 EXP-2024-001
    submitter_id VARCHAR(36) NOT NULL,     -- 提交人ID（外键指向users.id）
    title VARCHAR(200) NOT NULL,           -- 报销标题
    total_amount DECIMAL(12, 2) NOT NULL DEFAULT 0,  -- 总金额
    status VARCHAR(20) NOT NULL DEFAULT 'draft',  -- 状态：draft/submitted/approved/rejected
    submitted_at TIMESTAMP,                -- 提交时间
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submitter_id) REFERENCES users(id)
);