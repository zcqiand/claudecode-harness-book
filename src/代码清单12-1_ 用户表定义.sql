-- 摘自 code/expense-reimbursement/backend/src/main/resources/db/migration/V1__init_expense_report.sql
-- 用户表骨架（项目当前阶段把 applicant_id / approver_id 简化为 BIGINT，
-- 第 12 章后续扩展会把它建出来作为独立 user 表）
CREATE TABLE app_user (
    id           BIGSERIAL PRIMARY KEY,
    username     VARCHAR(50)  NOT NULL UNIQUE,
    email        VARCHAR(100) NOT NULL UNIQUE,
    department   VARCHAR(100),
    role         VARCHAR(20)  NOT NULL DEFAULT 'employee',
    manager_id   BIGINT REFERENCES app_user(id),
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at   TIMESTAMPTZ  NOT NULL DEFAULT now()
);