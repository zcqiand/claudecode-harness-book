CREATE TABLE expense_items (
    id VARCHAR(36) PRIMARY KEY,           -- UUID主键
    report_id VARCHAR(36) NOT NULL,       -- 所属报销单ID（外键指向expense_reports.id）
    category VARCHAR(50) NOT NULL,        -- 费用类别：差旅/交通/餐饮/办公/其他
    description VARCHAR(500),             -- 费用描述
    amount DECIMAL(12, 2) NOT NULL,       -- 金额
    expense_date DATE NOT NULL,           -- 费用发生日期
    receipt_url VARCHAR(500),            -- 发票图片URL
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (report_id) REFERENCES expense_reports(id) ON DELETE CASCADE
);