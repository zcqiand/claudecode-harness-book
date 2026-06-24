-- 摘自 code/expense-reimbursement/backend/src/main/resources/db/migration/V1__init_expense_report.sql
CREATE TABLE expense_report (
    id            BIGSERIAL PRIMARY KEY,
    applicant_id  BIGINT NOT NULL,
    amount        NUMERIC(12, 2) NOT NULL CHECK (amount >= 0),
    reason        VARCHAR(500),
    status        VARCHAR(20) NOT NULL DEFAULT 'DRAFT'
                  CHECK (status IN ('DRAFT', 'SUBMITTED', 'APPROVED', 'REJECTED', 'PAID')),
    created_at    TIMESTAMPTZ NOT NULL,
    updated_at    TIMESTAMPTZ NOT NULL
);

CREATE INDEX idx_expense_report_applicant_status
    ON expense_report (applicant_id, status);
CREATE INDEX idx_expense_report_status
    ON expense_report (status);