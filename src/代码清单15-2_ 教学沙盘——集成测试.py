# 教学沙盘：仅演示模块协作测试，真实场景应连接真实组件
def test_submit_and_approve_flow(db, approver):
    report_id = db.create_report(items=[{"amount": 100}])
    assert approver.submit(report_id) is True
    assert approver.approve(report_id) is True
    assert db.get_report(report_id)["status"] == "approved"
# 教学沙盘结束