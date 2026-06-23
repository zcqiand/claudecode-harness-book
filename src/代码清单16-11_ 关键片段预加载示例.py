def key_context_preload_prompt(task: str, key_facts: list) -> str:
    """关键片段预加载：只注入最相关的信息片段"""

    facts_str = "\n".join([f"- {fact}" for fact in key_facts])

    prompt = f"""## 关键事实（与当前任务直接相关）
{facts_str}

## 任务
{task}

## 要求
如果上述信息不足以完成任务，请明确指出缺少什么信息。"""

    return prompt

# 示例：报销单审批决策
key_facts = [
    "张三提交了金额1500元的差旅报销单",
    "部门经理角色，当前待审批列表有3条",
    "该报销单已附发票，发票金额与报销单一致"
]

prompt = key_context_preload_prompt(
    task="判断张三是否可以审批通过这笔1500元的差旅报销单",
    key_facts=key_facts
)