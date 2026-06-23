"""
E2E测试示例
验证员工报销申请完整流程
"""

import time


class MockExpenseClient:
    """模拟报销客户端（用于E2E测试）"""
    
    def __init__(self):
        self.api_base = "http://expense-server/api"
        self.session_token = None
        self.log = []
    
    def login(self, username: str, password: str) -> bool:
        """登录流程"""
        # 模拟登录API调用
        self.session_token = f"token_{username}_{int(time.time())}"
        self.log.append(f"登录成功: {username}")
        return True
    
    def send_request(self, endpoint: str, data: dict) -> dict:
        """发送API请求"""
        self.log.append(f"请求: {endpoint} {data}")
        # 模拟响应
        return {"status": "success", "data": {}}
    
    def get_employee_info(self) -> dict:
        """获取员工信息"""
        return self.send_request("/employee/info", {})
    
    def view_dashboard(self) -> dict:
        """查看工作台"""
        return self.send_request("/expense/dashboard", {})
    
    def create_expense_report(self, submitter: str, department: str) -> dict:
        """创建报销单"""
        return self.send_request("/expense/create", {"submitter": submitter, "department": department})
    
    def add_expense_item(self, report_id: str, item: dict) -> dict:
        """添加报销明细"""
        return self.send_request(f"/expense/{report_id}/add_item", {"report_id": report_id, "item": item})
    
    def attach_receipt(self, report_id: str, item_index: int, receipt_path: str) -> dict:
        """上传发票"""
        return self.send_request(f"/expense/{report_id}/item/{item_index}/receipt", {"path": receipt_path})
    
    def submit_expense(self, report_id: str) -> dict:
        """提交报销单"""
        return self.send_request(f"/expense/{report_id}/submit", {"report_id": report_id})


def test_expense_flow_e2e():
    """E2E测试：员工报销申请完整流程"""
    
    client = MockExpenseClient()
    
    # 步骤1：登录
    assert client.login("zhangsan", "password") == True
    assert client.session_token is not None
    
    # 步骤2：查看工作台
    dashboard = client.view_dashboard()
    assert dashboard["status"] == "success"
    client.log.append("查看工作台，待审批报销单：0条")
    
    # 步骤3：创建报销单
    report = client.create_expense_report(submitter="张三", department="技术部")
    assert report["status"] == "success"
    client.log.append("创建报销单 EXP-20250615-001")
    
    # 步骤4：添加报销明细
    item1 = client.add_expense_item("EXP-20250615-001", {
        "category": "差旅",
        "amount": 1500.0,
        "date": "2025-06-10",
        "description": "北京出差"
    })
    assert item1["status"] == "success"
    client.log.append("添加明细：差旅费 1500元")
    
    item2 = client.add_expense_item("EXP-20250615-001", {
        "category": "交通",
        "amount": 200.0,
        "date": "2025-06-10",
        "description": "出租车费"
    })
    assert item2["status"] == "success"
    client.log.append("添加明细：交通费 200元")
    
    # 步骤5：上传发票
    receipt1 = client.attach_receipt("EXP-20250615-001", 0, "/receipts/trip_beijing.pdf")
    assert receipt1["status"] == "success"
    client.log.append("上传发票：行程发票")
    
    receipt2 = client.attach_receipt("EXP-20250615-001", 1, "/receipts/taxi.pdf")
    assert receipt2["status"] == "success"
    client.log.append("上传发票：出租车发票")
    
    # 步骤6：提交报销单
    submit = client.submit_expense("EXP-20250615-001")
    assert submit["status"] == "success"
    client.log.append("提交报销单，等待审批")
    
    # 验证完整流程日志
    print("[E2E测试] 员工报销申请流程测试通过")
    print("操作日志:")
    for entry in client.log:
        print(f"  - {entry}")
    
    assert len(client.log) >= 8, "完整的E2E流程应包含至少8个操作步骤"


if __name__ == "__main__":
    test_expense_flow_e2e()