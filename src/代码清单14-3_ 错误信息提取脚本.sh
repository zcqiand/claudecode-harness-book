# 报销系统错误信息提取——用 Spring Boot Actuator + jq，不需要写 Python
# 1. 拉最近 100 行后端日志，过滤 ERROR/WARN
docker compose logs backend --tail 100 2>&1 | grep -E "ERROR|WARN" > recent-errors.log

# 2. 提取异常堆栈的关键帧（类名 + 方法名 + 行号）
grep -E "at com\.zcqiand\.expense" recent-errors.log | head -20

# 3. 看健康检查与 Flyway 迁移状态
curl -s http://localhost:8080/actuator/health
psql $DATABASE_URL -c "SELECT version, success FROM flyway_schema_history ORDER BY installed_rank DESC LIMIT 5;"

# 4. 把以上输出贴给 Claude Code，配合代码清单 14-2 的提示词模板