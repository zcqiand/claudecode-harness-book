"""
分步执行上下文管理器
演示步骤间上下文如何传递、检查点如何保存与恢复
"""

from dataclasses import dataclass, field
from typing import Optional, Any
import json
import time


@dataclass
class StepContext:
    """步骤上下文"""
    step_id: str
    step_name: str
    input_data: dict
    output_data: Optional[dict] = None
    status: str = "pending"  # pending, running, completed, failed
    error: Optional[str] = None
    timestamp: float = field(default_factory=time.time)


@dataclass
class Checkpoint:
    """检查点"""
    checkpoint_id: str
    step_index: int  # 在第几个步骤后保存
    context_snapshot: dict  # 上下文的快照
    timestamp: float = field(default_factory=time.time)


class StepContextManager:
    """
    分步执行上下文管理器
    管理步骤间的上下文传递和检查点保存与恢复
    """

    def __init__(self, checkpoint_frequency: int = 5):
        self.checkpoint_frequency = checkpoint_frequency
        self.steps: list[StepContext] = []
        self.checkpoints: list[Checkpoint] = []
        self.current_step_index: int = 0

    def add_step(self, step: StepContext):
        """添加步骤"""
        self.steps.append(step)
        self.current_step_index = len(self.steps) - 1

    def update_step_output(self, step_id: str, output: dict):
        """更新步骤输出"""
        for step in self.steps:
            if step.step_id == step_id:
                step.output_data = output
                step.status = "completed"
                step.timestamp = time.time()
                break

    def get_context_for_step(self, step_id: str) -> dict:
        """
        获取某个步骤需要的上下文
        累积传递：之前所有步骤的输入输出都包含在内
        """
        context = {
            "project_info": {
                "name": "示例博客系统",
                "language": "Python",
                "framework": "Flask"
            },
            "steps_summary": []
        }

        for step in self.steps:
            # 只包含已完成的步骤
            if step.status == "completed":
                step_summary = {
                    "step_id": step.step_id,
                    "step_name": step.step_name,
                    "output": step.output_data
                }
                context["steps_summary"].append(step_summary)

        return context

    def save_checkpoint(self, checkpoint_id: str) -> Checkpoint:
        """
        保存检查点
        在关键步骤后保存当前状态
        """
        checkpoint = Checkpoint(
            checkpoint_id=checkpoint_id,
            step_index=len(self.steps),
            context_snapshot=self.get_context_for_step(f"step_{len(self.steps)}")
        )
        self.checkpoints.append(checkpoint)
        print(f"[检查点] 已保存检查点 {checkpoint_id}（步骤 {checkpoint.step_index}）")
        return checkpoint

    def restore_from_checkpoint(self, checkpoint_id: str) -> bool:
        """
        从检查点恢复
        恢复到指定检查点之后的状态
        """
        target_checkpoint = None
        for cp in self.checkpoints:
            if cp.checkpoint_id == checkpoint_id:
                target_checkpoint = cp
                break

        if not target_checkpoint:
            print(f"[错误] 找不到检查点 {checkpoint_id}")
            return False

        # 恢复步骤列表到检查点保存的位置
        self.steps = self.steps[:target_checkpoint.step_index]
        self.current_step_index = len(self.steps) - 1
        print(f"[恢复] 已从检查点 {checkpoint_id} 恢复（恢复到步骤 {target_checkpoint.step_index}）")
        return True

    def auto_checkpoint(self):
        """
        自动检查是否需要保存检查点
        每隔checkpoint_frequency个步骤保存一次
        """
        if len(self.steps) > 0 and len(self.steps) % self.checkpoint_frequency == 0:
            checkpoint_id = f"checkpoint_{len(self.steps)}"
            self.save_checkpoint(checkpoint_id)

    def get_execution_summary(self) -> dict:
        """获取执行摘要"""
        completed = sum(1 for s in self.steps if s.status == "completed")
        failed = sum(1 for s in self.steps if s.status == "failed")
        return {
            "total_steps": len(self.steps),
            "completed": completed,
            "failed": failed,
            "pending": len(self.steps) - completed - failed,
            "checkpoints_saved": len(self.checkpoints)
        }


# 使用示例：开发博客系统的分步执行
def demo_blog_development():
    """
    演示：开发博客系统的分步执行上下文管理
    """
    print("=== 演示：开发博客系统的分步执行 ===\n")

    manager = StepContextManager(checkpoint_frequency=3)

    # 步骤1：设计用户数据模型
    step1 = StepContext(
        step_id="step_1",
        step_name="设计用户数据模型",
        input_data={"requirements": "支持用户注册、登录、找回密码"}
    )
    manager.add_step(step1)

    # 模拟步骤1执行并输出
    step1_output = {
        "user_table": {
            "columns": ["id", "username", "email", "password_hash", "created_at"],
            "indexes": ["email UNIQUE"]
        }
    }
    manager.update_step_output("step_1", step1_output)
    print(f"[步骤1] 完成：{step1.name}")

    # 步骤2：实现用户注册功能
    step2 = StepContext(
        step_id="step_2",
        step_name="实现用户注册功能",
        input_data=manager.get_context_for_step("step_2")
    )
    manager.add_step(step2)

    step2_output = {
        "register_api": "/api/auth/register",
        "implementation": "POST方法，验证email格式，创建用户记录"
    }
    manager.update_step_output("step_2", step2_output)
    print(f"[步骤2] 完成：{step2.name}")

    # 自动检查点（每3步保存一次）
    manager.auto_checkpoint()

    # 步骤3：实现用户登录功能
    step3 = StepContext(
        step_id="step_3",
        step_name="实现用户登录功能",
        input_data=manager.get_context_for_step("step_3")
    )
    manager.add_step(step3)

    step3_output = {
        "login_api": "/api/auth/login",
        "implementation": "POST方法，验证账号密码，返回JWT token"
    }
    manager.update_step_output("step_3", step3_output)
    print(f"[步骤3] 完成：{step3.name}")

    # 步骤4：实现找回密码功能
    step4 = StepContext(
        step_id="step_4",
        step_name="实现找回密码功能",
        input_data=manager.get_context_for_step("step_4")
    )
    manager.add_step(step4)

    step4_output = {
        "reset_password_api": "/api/auth/reset-password",
        "implementation": "POST方法，发送重置邮件"
    }
    manager.update_step_output("step_4", step4_output)
    print(f"[步骤4] 完成：{step4.name}")

    # 再次自动检查点
    manager.auto_checkpoint()

    # 步骤5：实现博客文章API
    step5 = StepContext(
        step_id="step_5",
        step_name="实现博客文章API",
        input_data=manager.get_context_for_step("step_5")
    )
    manager.add_step(step5)

    step5_output = {
        "article_api": "/api/articles",
        "implementation": "CRUD操作，支持分页查询"
    }
    manager.update_step_output("step_5", step5_output)
    print(f"[步骤5] 完成：{step5.name}")

    # 显示执行摘要
    summary = manager.get_execution_summary()
    print(f"\n=== 执行摘要 ===")
    print(f"总步骤数: {summary['total_steps']}")
    print(f"已完成: {summary['completed']}")
    print(f"失败: {summary['failed']}")
    print(f"检查点保存数: {summary['checkpoints_saved']}")

    # 显示当前上下文（包含之前所有步骤的输出）
    print(f"\n=== 当前上下文内容 ===")
    current_context = manager.get_context_for_step("step_5")
    print(f"项目信息: {current_context['project_info']}")
    print(f"已完成的步骤数: {len(current_context['steps_summary'])}")


# 执行演示
demo_blog_development()