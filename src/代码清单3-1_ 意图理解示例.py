"""
控制平面的意图理解环节
这是一个真实可运行的脚本
"""
from anthropic import Anthropic

client = Anthropic()

def intent_recognition(user_input: str, project_context: dict) -> dict:
    """
    意图理解：解析用户输入，判断真实意图

    返回结构包含：
    - intent_type: 意图类型（modify/diagnose/explain/create...）
    - target_scope: 目标范围（函数名/文件路径/模块名...）
    - constraints: 约束条件（性能要求/兼容性要求...）
    - clarification_needed: 是否需要进一步澄清
    - clarification_questions: 需要澄清的问题列表
    """

    # 构建带上下文的提示
    context_prompt = f"""
项目背景：{project_context.get('description', '未知')}
项目语言：{project_context.get('language', '未知')}

用户输入：「{user_input}」

请分析用户输入，识别其真实意图。返回JSON格式：
{{
    "intent_type": "意图类型",
    "target_scope": "目标范围",
    "constraints": ["约束条件列表"],
    "clarification_needed": true/false,
    "clarification_questions": ["问题1", "问题2"]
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
project_context = {
    "description": "一个电商订单管理系统",
    "language": "Python",
    "main_modules": ["order", "payment", "inventory"]
}

user_input = "帮我优化一下订单处理的速度"
result = intent_recognition(user_input, project_context)

print(f"识别结果: {result}")