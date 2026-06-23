import json
from typing import Optional

def call_with_functions(prompt: str, functions: list) -> dict:
    """使用Function Calling调用模型"""

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
        tools=[
            {
                "name": func["name"],
                "description": func["description"],
                "input_schema": func["input_schema"]
            }
            for func in functions
        ]
    )

    # 模型返回的是函数调用，而不是普通文本
    if response.stop_reason == "tool_use":
        tool_calls = response.content[0].tool_use
        return {
            "function": tool_calls.name,
            "arguments": tool_calls.input
        }

    # 没有触发函数调用，返回普通文本
    return {
        "function": None,
        "text": response.content[0].text
    }

# 示例：查询报销单
result = call_with_functions(
    prompt="查询报销单EXP-20250615-001的信息",
    functions=functions
)

# result可能是：
# {"function": "get_expense_report_info", "arguments": {"report_id": "EXP-20250615-001"}}
# 而不是一段需要解析的自由文本