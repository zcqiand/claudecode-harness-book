// API 形态示意，非项目部署代码——本项目走 schema-in-prompt（见 16-2/16-9）。
// 此处仅展示 Anthropic Java SDK（本项目 version-lock 2.40.1）tool-use 的真实 API 形态。
import com.anthropic.client.okhttp.AnthropicOkHttpClient;
import com.anthropic.client.AnthropicClient;
import com.anthropic.models.messages.*;

public class ExpenseToolExample {

    /** 查询报销单信息的工具。
     *  注意：inputSchema(...) 接收的是 Tool.InputSchema 对象（不是 JSON 字符串）。
     *  Tool.InputSchema 用 Tool.InputSchema.builder()
     *      .type(JsonValue).properties(...).required(List<String>).build() 构造，
     *  较繁琐，完整写法见 Anthropic Java SDK 文档；此处用占位方法 buildReportSchema() 省略细节。 */
    private static Tool getExpenseReportTool() {
        return Tool.builder()
                .name("get_expense_report")
                .description("查询报销单信息")
                .inputSchema(buildReportSchema())   // 返回 Tool.InputSchema，不是 JSON 文本
                .build();
    }

    private static Tool approveExpenseTool() {
        return Tool.builder()
                .name("approve_expense")
                .description("审批通过报销单")
                .inputSchema(buildApproveSchema())  // 同上：Tool.InputSchema 占位
                .build();
    }

    public static void main(String[] args) {
        AnthropicClient client = AnthropicOkHttpClient.fromEnv();
        Tool getExpenseReport = getExpenseReportTool();
        Tool approveExpense   = approveExpenseTool();

        MessageCreateParams params = MessageCreateParams.builder()
                .maxTokens(1024L)
                .model(Model.CLAUDE_OPUS_4_7)
                .addUserMessage("帮我查询报销单 ID=42 的信息")
                // 用链式 addTool(...) 逐个加工具；tools(...) 要的是 List<ToolUnion>，
                // 与 List<Tool> 泛型不兼容，故此处不用 .tools(List.of(...))。
                .addTool(getExpenseReport)
                .addTool(approveExpense)
                .build();

        Message message = client.messages().create(params);

        // message.stopReason() 返回 Optional<StopReason>（不是裸值）。
        // 命中工具时为 Optional.of(StopReason.TOOL_USE)，content 里带 ToolUseBlock；
        // 没命中时是 Optional.of(StopReason.END_TURN)，content 里是 TextBlock。
        boolean toolUsed = message.stopReason()
                .filter(r -> r == StopReason.TOOL_USE)
                .isPresent();
        // message.content() 返回 List<ContentBlock>，命中工具时可从中取 ToolUseBlock。
        System.out.println("toolUsed=" + toolUsed);
    }
}