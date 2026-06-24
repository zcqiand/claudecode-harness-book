// 教学沙盘：仅演示 E2E 形态（从 HTTP 入口到状态码），真实 E2E 应连接 staging 环境
@org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc
@org.springframework.boot.test.context.SpringBootTest
class ExpenseEndToEndTest {
    @org.springframework.beans.factory.annotation.Autowired
    org.springframework.test.web.servlet.MockMvc mvc;

    @org.junit.jupiter.api.Test
    void userSubmitsExpenseEndToEnd() throws Exception {
        mvc.perform(org.springframework.test.web.servlet.request.MockMvcRequestBuilders
                .post("/api/expenses/1/submit")
                .header("X-User-Id", "1"))
           .andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers.status().isOk());
    }
}
// 教学沙盘结束