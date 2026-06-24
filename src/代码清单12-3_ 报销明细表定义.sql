-- 报销明细表（项目第 12 章扩展迁移，未在 V1/V2 中实装，此处给出设计骨架）
CREATE TABLE expense_item (
    id            BIGSERIAL PRIMARY KEY,
    expense_id    BIGINT NOT NULL REFERENCES expense_report(id) ON DELETE CASCADE,
    category      VARCHAR(50) NOT NULL,
    description   VARCHAR(500),
    amount        NUMERIC(12, 2) NOT NULL CHECK (amount >= 0),
    expense_date  DATE NOT NULL,
    receipt_url   VARCHAR(500),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_expense_item_expense ON expense_item (expense_id);