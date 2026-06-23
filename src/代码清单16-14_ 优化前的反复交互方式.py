def naive_expense_query(expense_report_id: str) -> dict:
    """优化前：反复交互方式"""

    # 第1次交互：模糊查询
    prompt1 = f"查询报销单{expense_report_id}的信息"
    result1 = call_model(prompt1)
    # 结果：返回了自由文本格式，无法直接使用

    # 第2次交互：要求JSON格式
    prompt2 = f"请以JSON格式返回报销单信息：{result1}"
    result2 = call_model(prompt2)
    # 结果：返回了JSON，但字段不完整

    # 第3次交互：补充缺失字段
    prompt3 = f"补全JSON中的department、items、submitted_at字段：{result2}"
    result3 = call_model(prompt3)
    # 结果：终于得到可用的完整JSON

    return json.loads(result3)
    # 总计：3次交互，约6000 Token消耗