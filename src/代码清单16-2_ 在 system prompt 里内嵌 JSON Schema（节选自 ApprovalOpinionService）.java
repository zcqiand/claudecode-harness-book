public class ApprovalOpinionService {

    /** 内嵌的 JSON Schema——把模型输出约束成 ApprovalOpinion 三字段结构。 */
    private static final String OPINION_SCHEMA = """
            {
              "type": "object",
              "additionalProperties": false,
              "required": ["summary", "reasoning", "suggestion"],
              "properties": {
                "summary":   { "type": "string", "minLength": 1,
                               "description": "一句话结论" },
                "reasoning": { "type": "string", "minLength": 1,
                               "description": "判断依据" },
                "suggestion":{ "type": "string", "minLength": 1,
                               "description": "给审批人的可操作建议" }
              }
            }
            """;

    private static final String SYSTEM_PROMPT = """
            你是一名严谨的企业财务审批助手。你的任务是根据给定的报销单信息
            与审批历史，生成一条结构化的审批意见。

            输出格式约束（严格遵守）：
            - 只输出一个 JSON 对象，不要任何 Markdown 代码块标记、不要任何
              解释性文字、不要前缀后缀
            - JSON 必须符合下面的 JSON Schema：
            """ + OPINION_SCHEMA + """

            字段语义：
            - summary   一句话结论（如：建议批准 / 建议驳回 / 建议补充材料）
            - reasoning 判断依据：结合金额、事由、审批历史给出推理过程
            - suggestion 给审批人的可操作建议（如：请补充发票编号）

            若之前的输出有错误，错误信息会作为新输入回传给你，请据此修正后
            重新输出严格符合 Schema 的 JSON。
            """;
}