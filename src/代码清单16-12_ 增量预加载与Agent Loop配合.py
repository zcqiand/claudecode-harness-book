def incremental_preload_loop(task: str, max_iterations: int = 5):
    """增量预加载循环：每步只注入下一步最需要的信息"""

    context = {}
    iteration = 0

    while iteration < max_iterations:
        # 生成当前步骤的prompt（只含必要信息）
        prompt = generate_step_prompt(task, context, iteration)

        # 执行步骤
        result = execute_step(prompt)

        # 根据结果更新上下文
        context = update_context(context, result)

        # 检查是否完成
        if check_completion(result):
            break

        iteration += 1

    return context

def generate_step_prompt(task: str, context: dict, step: int) -> str:
    """生成单步prompt，每次只注入当前步骤最需要的上下文"""

    # 增量策略：每步只注入与该步相关的信息
    step_contexts = {
        0: "报销单基本信息和提交背景",
        1: "当前审批状态和历史记录",
        2: "当前用户角色和权限",
        3: "部门预算和使用情况",
        4: "最终审批决策"
    }

    context_desc = step_contexts.get(step, "当前状态汇总")

    prompt = f"""## 任务
{task}

## 步骤 {step}：{context_desc}
{format_context(context, step)}

请执行当前步骤的任务。"""

    return prompt