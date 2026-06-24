INSERT INTO expense_report (applicant_id, amount, reason, status, created_at, updated_at)
VALUES (1, 1500.00, '北京出差报销', 'DRAFT', now(), now())
RETURNING id;