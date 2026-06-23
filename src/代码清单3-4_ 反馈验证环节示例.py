"""
控制平面的反馈验证环节
这是一个真实可运行的脚本
"""
from anthropic import Anthropic

client = Anthropic()

def feedback_verification(execution_result: dict, expected_outcome: str, project_context: dict) -> dict:
    """
    反馈验证：检查执行结果是否符合预期

    返回结构包含：
    - verified: 是否通过验证
    - issues: 发现的问题列表
    - next_action: 下一步动作（continue/retry/abort/success）
    - reasoning: 决策理由
    """

    context_prompt = f"""
项目背景：{project_context.get('description', '未知')}
预期结果：{expected_outcome}
执行结果：{execution_result}

请验证执行结果是否符合预期。返回JSON格式：
{{
    "verified": true/false,
    "issues": ["问题1", "问题2"],
    "next_action": "continue/retry/abort/success",
    "reasoning": "决策理由"
}}
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        messages=[
            {"role": "user", "content": context_prompt}
        ]
    )

    import json
    result = json.loads(response.content[0].text)
    return result


# 使用示例
execution_result = {
    "success": True,
    "output": "分析完成，发现2个性能瓶颈"
}

expected_outcome = "分析完成，发现性能瓶颈"
project_context = {"description": "电商订单管理系统"}

feedback = feedback_verification(execution_result, expected_outcome, project_context)
print(f"反馈结果: {feedback}")