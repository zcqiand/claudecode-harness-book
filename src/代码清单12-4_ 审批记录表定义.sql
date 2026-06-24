-- 摘自 code/expense-reimbursement/backend/src/main/resources/db/migration/V2__add_approval_record.sql
CREATE TABLE approval_record (
    id              BIGSERIAL PRIMARY KEY,
    expense_id      BIGINT NOT NULL REFERENCES expense_report(id),
    approver_id     BIGINT NOT NULL,
    level           VARCHAR(30) NOT NULL
                    CHECK (level IN ('MANAGER', 'FINANCE_DIRECTOR')),
    decision        VARCHAR(20) NOT NULL
                    CHECK (decision IN ('APPROVED', 'REJECTED')),
    reason          VARCHAR(500),
    created_at      TIMESTAMPTZ NOT NULL,
    CONSTRAINT chk_reject_must_have_reason
        CHECK (decision <> 'REJECTED' OR reason IS NOT NULL)
);

CREATE INDEX idx_approval_record_expense
    ON approval_record (expense_id, created_at);