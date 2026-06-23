# 教学沙盘：仅演示单元测试形态，真实 CI 中由 pytest 直接调用业务代码
def calculate_total(items):
    return sum(i["amount"] for i in items if i["amount"] > 0)

def test_calculate_total():
    assert calculate_total([{"amount": 100}, {"amount": 50}]) == 150
    assert calculate_total([{"amount": -1}, {"amount": 0}]) == 0
    assert calculate_total([]) == 0
# 教学沙盘结束