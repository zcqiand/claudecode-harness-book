"""
串行调用示例
演示步骤之间有依赖时的工具编排
"""

def serial_tool_chaining():
    """
    串行调用示例：用户注册流程
    步骤：验证邮箱 → 创建用户 → 发送欢迎邮件
    """

    print("=== 串行调用示例：用户注册流程 ===")

    print("\n[步骤1] 验证邮箱...")
    email = "user@example.com"
    email_valid = validate_email(email)
    print(f"  邮箱验证结果: {email_valid}")

    if not email_valid["valid"]:
        return {"success": False, "error": "邮箱无效"}

    print("\n[步骤2] 创建用户...")
    user_data = {
        "email": email,
        "username": email_valid["suggested_username"]
    }
    user_created = create_user(user_data)
    print(f"  用户创建结果: {user_created}")

    if not user_created["success"]:
        return {"success": False, "error": "用户创建失败"}

    print("\n[步骤3] 发送欢迎邮件...")
    email_sent = send_welcome_email(user_created["user_id"])
    print(f"  邮件发送结果: {email_sent}")

    return {
        "success": True,
        "user_id": user_created["user_id"],
        "email_sent": email_sent["sent"]
    }


def validate_email(email: str) -> dict:
    """模拟邮箱验证"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    is_valid = bool(re.match(pattern, email))
    username = email.split('@')[0] if is_valid else None
    return {
        "valid": is_valid,
        "suggested_username": username
    }


def create_user(user_data: dict) -> dict:
    """模拟创建用户"""
    import random
    success = random.random() > 0.1
    return {
        "success": success,
        "user_id": f"user_{random.randint(1000, 9999)}" if success else None
    }


def send_welcome_email(user_id: str) -> dict:
    """模拟发送欢迎邮件"""
    return {
        "sent": True,
        "message_id": f"msg_{user_id}_welcome"
    }


result = serial_tool_chaining()
print(f"\n最终结果: {result}")