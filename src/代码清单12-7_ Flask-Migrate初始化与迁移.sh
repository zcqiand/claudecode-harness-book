# Flyway 工作流——不需要在 Python 里手动初始化，Spring Boot 启动时自动跑
# 完整迁移脚本在 backend/src/main/resources/db/migration/

# 应用已发布的迁移：
#   spring.flyway.enabled=true （application.yml 默认开）
#   Spring Boot 启动 → Flyway 扫 db/migration/ → 按 V{N}__*.sql 顺序应用

# 查看迁移状态（开发期）：
psql $DATABASE_URL -c "SELECT version, description, success FROM flyway_schema_history ORDER BY installed_rank;"

# 新增迁移文件命名约定（不可改已应用文件——Flyway 会校验 checksum）：
#   V1__init_expense_report.sql
#   V2__add_approval_record.sql
#   V3__add_expense_item.sql          ← 下一次 schema 变更