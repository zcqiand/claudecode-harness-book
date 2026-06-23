import json
from typing import Optional, Callable, Any
from dataclasses import dataclass
from enum import Enum

class ValidationError(Exception):
    """验证错误"""
    def __init__(self, field: str, expected: str, actual: Any):
        self.field = field
        self.expected = expected
        self.actual = actual
        super().__init__(f"字段'{field}'验证失败：期望{expected}，实际{actual}")


@dataclass
class ValidationResult:
    """验证结果"""
    passed: bool
    errors: list[str]
    fixed_output: Optional[dict] = None


def validate_and_repair(
    output: str,
    schema: dict,
    business_rules: Optional[list[Callable]] = None,
    max_repair_attempts: int = 2
) -> ValidationResult:
    """验证与修复循环主函数"""

    errors = []
    repair_attempts = 0

    while repair_attempts <= max_repair_attempts:
        # 尝试解析JSON
        try:
            parsed = json.loads(output)
        except json.JSONDecodeError as e:
            errors.append(f"JSON解析失败：{str(e)}")
            return ValidationResult(passed=False, errors=errors)

        # 格式验证
        format_errors = validate_format(parsed, schema)
        errors.extend(format_errors)

        # 业务规则验证
        if business_rules:
            for rule in business_rules:
                rule_errors = rule(parsed)
                errors.extend(rule_errors)

        # 如果没有错误，验证通过
        if not errors:
            return ValidationResult(passed=True, errors=[], fixed_output=parsed)

        # 有错误，尝试修复
        if repair_attempts < max_repair_attempts:
            # 构建修复Prompt
            fix_prompt = build_fix_prompt(output, errors)
            output = call_model(fix_prompt)
            repair_attempts += 1
        else:
            # 达到最大修复次数，返回失败
            break

    return ValidationResult(passed=False, errors=errors)


def validate_format(data: dict, schema: dict) -> list[str]:
    """格式验证：检查数据类型和取值范围"""
    errors = []

    # 检查必需字段
    required_fields = schema.get("required", [])
    for field in required_fields:
        if field not in data:
            errors.append(f"缺少必需字段：{field}")

    # 检查类型
    properties = schema.get("properties", {})
    for field, field_schema in properties.items():
        if field in data:
            expected_type = field_schema.get("type")
            actual_value = data[field]

            if expected_type == "string" and not isinstance(actual_value, str):
                errors.append(f"字段'{field}'应为字符串，实际为{type(actual_value).__name__}")
            elif expected_type == "integer" and not isinstance(actual_value, int):
                errors.append(f"字段'{field}'应为整数，实际为{type(actual_value).__name__}")
            elif expected_type == "number" and not isinstance(actual_value, (int, float)):
                errors.append(f"字段'{field}'应为数字，实际为{type(actual_value).__name__}")

            # 枚举约束
            if "enum" in field_schema:
                if actual_value not in field_schema["enum"]:
                    errors.append(
                        f"字段'{field}'的值'{actual_value}'不在允许列表中：{field_schema['enum']}"
                    )

            # 范围约束
            if "minimum" in field_schema:
                if isinstance(actual_value, (int, float)) and actual_value < field_schema["minimum"]:
                    errors.append(
                        f"字段'{field}'的值{actual_value}小于最小值{field_schema['minimum']}"
                    )
            if "maximum" in field_schema:
                if isinstance(actual_value, (int, float)) and actual_value > field_schema["maximum"]:
                    errors.append(
                        f"字段'{field}'的值{actual_value}大于最大值{field_schema['maximum']}"
                    )

    return errors


def expense_business_rules(data: dict) -> list[str]:
    """报销业务的规则验证"""
    errors = []

    if "expense_report" in data and data["expense_report"]:
        report = data["expense_report"]

        # 金额必须 > 0
        if "amount" in report:
            if report["amount"] <= 0:
                errors.append(f"报销金额必须大于0：{report['amount']}")

        # 状态约束：draft才能修改
        if "status" in report:
            if report["status"] not in ["draft", "submitted", "approved", "rejected", "reimbursed"]:
                errors.append(f"状态值非法：{report['status']}")

        # 发票金额合计必须与报销单总金额一致
        if "items" in report:
            total_from_items = sum(item.get("amount", 0) for item in report["items"])
            if abs(total_from_items - report.get("amount", 0)) > 0.01:
                errors.append(f"发票金额合计({total_from_items})与报销单总金额({report.get('amount', 0)})不一致")

        # submitted后才能审批
        if "status" in report and report["status"] == "approved":
            # 验证前置状态
            pass  # 由调用方验证

    return errors


def build_fix_prompt(output: str, errors: list[str]) -> str:
    """构建修复Prompt"""
    errors_str = "\n".join([f"- {e}" for e in errors])

    prompt = f"""请修复以下JSON输出中的问题：

原始输出：
{output}

发现的问题：
{errors_str}

请直接返回修复后的JSON，不要包含任何解释。"""

    return prompt