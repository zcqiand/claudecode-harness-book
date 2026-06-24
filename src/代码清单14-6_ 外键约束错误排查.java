// 外键约束错误——JPA 层抛 DataIntegrityViolationException
// 由 GlobalExceptionHandler 兜底翻译成 500 ApiResponse.error
//
// 排查方式：把 H2 测试库切换成 Testcontainers 真实 PostgreSQL，
// 让外键约束在测试期就暴露：
//
// @Testcontainers
// @SpringBootTest
// class ExpenseRepositoryPgTests {
//     @Container static PostgreSQLContainer<?> pg = new PostgreSQLContainer<>("postgres:16-alpine");
//     // ... @DynamicPropertySource 注入容器 JDBC URL
// }
//
// 第 15 章会讲 Testcontainers 完整用法。