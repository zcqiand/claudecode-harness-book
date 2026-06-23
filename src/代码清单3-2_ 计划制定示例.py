"""
控制平面的计划制定环节
这是一个真实可运行的脚本
"""
from anthropic import Anthropic

client = Anthropic()

def plan_generation(intent_result: dict, project_context: dict) -> dict:
    """
    计划制定：将意图理解结果转化为可执行计划

    返回结构包含：
    - plan_id: 计划编号
    - steps: 执行步骤列表，每步包含：
        - step_id: 步骤编号
        - action: 动作类型（read/write/execute/analyze...）
        - target: 目标对象（文件路径/函数名...）
        - expected_outcome: 预期结果
        - verification_method: 验证方法
        - rollback_plan: 回滚方案
    - estimated_steps: 预计步骤数
    - estimated_time: 预计时间
    """

    context_prompt = f"""
项目背景：{project_context.get('description', '未知')}
意图理解结果：{intent_result}

请将上述意图转化为可执行的计划。返回JSON格式：
{{
    "plan_id": "PLAN-001",
    "steps": [
        {{
            "step_id": 1,
            "action": "动作类型",
            "target": "目标对象",
            "expected_outcome": "预期结果",
            "verification_method": "验证方法",
            "rollback_plan": "回滚方案"
        }}
    ],
    "estimated_steps": 数字,
    "estimated_time": "预计时间"
}}
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": context_prompt}
        ]
    )

    import json
    result = json.loads(response.content[0].text)
    return result


# 使用示例
intent_result = {
    "intent_type": "optimize",
    "target_scope": "order processing module",
    "constraints": ["响应时间<200ms", "支持高并发"],
    "clarification_needed": False
}

project_context = {
    "description": "一个电商订单管理系统",
    "language": "Python"
}

plan = plan_generation(intent_result, project_context)
print(f"执行计划: {plan}")