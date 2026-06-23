from typing import Literal

# 定义可调用的报销相关函数
functions = [
    {
        "name": "get_expense_report_info",
        "description": "查询报销单信息",
        "input_schema": {
            "type": "object",
            "properties": {
                "report_id": {
                    "type": "string",
                    "description": "报销单编号，格式 EXP-YYYYMMDD-XXX"
                }
            },
            "required": ["report_id"]
        }
    },
    {
        "name": "create_expense_report",
        "description": "创建报销单",
        "input_schema": {
            "type": "object",
            "properties": {
                "submitter": { "type": "string" },
                "department": { "type": "string" },
                "items": {
                    "type": "array",
                    "items": {
                        "category": { "type": "string" },
                        "amount": { "type": "number" },
                        "date": { "type": "string" },
                        "description": { "type": "string" },
                        "receipt": { "type": "boolean" }
                    }
                }
            },
            "required": ["submitter", "department", "items"]
        }
    },
    {
        "name": "approve_expense",
        "description": "审批通过报销单",
        "input_schema": {
            "type": "object",
            "properties": {
                "report_id": { "type": "string" },
                "approver_comment": { "type": "string" }
            },
            "required": ["report_id", "approver_comment"]
        }
    },
    {
        "name": "reject_expense",
        "description": "审批拒绝报销单",
        "input_schema": {
            "type": "object",
            "properties": {
                "report_id": { "type": "string" },
                "reject_reason": { "type": "string" }
            },
            "required": ["report_id", "reject_reason"]
        }
    }
]