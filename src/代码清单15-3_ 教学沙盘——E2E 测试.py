# 教学沙盘：仅演示 E2E 形态，真实 E2E 应连接 staging 环境
def test_user_submits_expense_end_to_end(client):
    client.login("alice", "pw")
    rid = client.create_report()
    client.add_item(rid, amount=100)
    assert client.submit(rid).status_code == 200
# 教学沙盘结束