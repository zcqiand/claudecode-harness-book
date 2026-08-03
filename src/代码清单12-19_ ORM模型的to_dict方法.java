// Spring Boot + Jackson 不需要 to_dict —— Entity 的 getter 自动序列化为 JSON
// 例如 ExpenseReport.getId() → JSON 的 "id" 字段
//
// 如需自定义序列化（如隐藏敏感字段），用 Jackson 注解：
//
// @JsonProperty("amount")             // 重命名 JSON 字段
// @JsonIgnore                         // 序列化时忽略该字段
// @JsonFormat(pattern = "yyyy-MM-dd") // 自定义日期格式
//
// 请求体反序列化同理：@RequestBody CreateExpenseRequest 自动把 JSON 映射到 record。