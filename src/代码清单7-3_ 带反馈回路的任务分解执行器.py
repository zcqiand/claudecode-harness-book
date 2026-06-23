"""
带反馈回路的任务分解执行器
演示任务分解与反馈验证如何配合工作
"""

from dataclasses import dataclass, field
from typing import Optional, Callable, Any
from enum import Enum
import json


class ExecutionStatus(Enum):
    """执行状态"""
    SUCCESS = "success"
    NEEDS_RETRY = "needs_retry"
    NEEDS_ADJUSTMENT = "needs_adjustment"
    FAILED = "failed"


@dataclass
class TaskOutput:
    """任务输出"""
    status: ExecutionStatus
    data: Optional[dict] = None
    error: Optional[str] = None
    feedback: Optional[str] = None
    retry_count: int = 0


class TaskDecomposer:
    """
    任务分解执行器
    将复杂任务分解为任务树，并按反馈回路执行
    """

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self.task_tree = {}  # 任务树：task_id -> TaskNode
        self.completed_tasks: set[str] = set()
        self.failed_tasks: dict[str, str] = {}  # task_id -> error

    def decompose(self, task: str) -> dict:
        """
        任务分解：将复杂任务分解为任务树
        这里用简单的示例，实际可能需要调用AI来分解
        """
        # 示例：博客系统开发任务的分解
        if "博客" in task or "blog" in task.lower():
            return {
                "task_id": "blog_system",
                "name": "博客系统开发",
                "subtasks": [
                    {"task_id": "design_db", "name": "设计数据库", "dependencies": []},
                    {"task_id": "implement_auth", "name": "实现用户认证", "dependencies": ["design_db"]},
                    {"task_id": "implement_article", "name": "实现文章功能", "dependencies": ["design_db"]},
                    {"task_id": "implement_ui", "name": "实现前端界面", "dependencies": ["implement_auth", "implement_article"]},
                    {"task_id": "test_integration", "name": "集成测试", "dependencies": ["implement_ui"]}
                ]
            }
        return {"task_id": task, "subtasks": []}

    def execute_task(self, task_id: str, task_fn: Callable) -> TaskOutput:
        """
        执行单个任务
        包含重试逻辑
        """
        for attempt in range(self.max_retries):
            try:
                print(f"  [执行] {task_id} (尝试 {attempt + 1}/{self.max_retries})")
                result = task_fn()

                # 验证结果（这里用简单的示例验证）
                if result.get("success"):
                    return TaskOutput(
                        status=ExecutionStatus.SUCCESS,
                        data=result.get("data"),
                        feedback=result.get("feedback", "验证通过")
                    )
                else:
                    # 验证失败，需要重试
                    return TaskOutput(
                        status=ExecutionStatus.NEEDS_RETRY,
                        error=result.get("error", "未知错误"),
                        retry_count=attempt + 1
                    )

            except Exception as e:
                if attempt == self.max_retries - 1:
                    return TaskOutput(
                        status=ExecutionStatus.FAILED,
                        error=str(e),
                        retry_count=attempt + 1
                    )

        return TaskOutput(
            status=ExecutionStatus.FAILED,
            error="超过最大重试次数",
            retry_count=self.max_retries
        )

    def verify_task_output(self, task_id: str, output: dict) -> tuple[bool, str]:
        """
        验证任务输出
        返回 (是否通过, 反馈信息)
        """
        if not output or not output.get("data"):
            return False, "输出为空"

        # 简单的验证逻辑
        data = output.get("data", {})
        if task_id == "design_db" and "tables" not in data:
            return False, "缺少tables定义"
        if task_id == "implement_auth" and "apis" not in data:
            return False, "缺少apis定义"

        return True, "验证通过"

    def run_with_feedback_loop(self, task: str, task_functions: dict[str, Callable]) -> dict:
        """
        带反馈回路的任务执行
        """
        print(f"\n=== 开始执行任务：{task} ===\n")

        # 任务分解
        decomposed = self.decompose(task)
        task_tree = decomposed["subtasks"]
        print(f"[分解] 共分解为 {len(task_tree)} 个子任务\n")

        results = {}

        for task_info in task_tree:
            task_id = task_info["task_id"]
            task_name = task_info["name"]

            print(f"[任务] {task_name} ({task_id})")

            # 检查依赖是否都完成
            dependencies = task_info.get("dependencies", [])
            if dependencies:
                missing_deps = [d for d in dependencies if d not in self.completed_tasks]
                if missing_deps:
                    print(f"  [跳过] 等待依赖完成: {missing_deps}")
                    continue

            # 执行任务
            if task_id not in task_functions:
                print(f"  [跳过] 无执行函数")
                continue

            task_fn = task_functions[task_id]
            output = self.execute_task(task_id, task_fn)

            # 验证输出
            is_valid, feedback = self.verify_task_output(task_id, output.data or {})
            print(f"  [验证] {feedback}")

            if output.status == ExecutionStatus.SUCCESS and is_valid:
                self.completed_tasks.add(task_id)
                results[task_id] = {
                    "status": "completed",
                    "output": output.data
                }
                print(f"  [完成] {task_id}\n")
            else:
                results[task_id] = {
                    "status": "failed",
                    "error": output.error or "验证失败",
                    "retry_count": output.retry_count
                }
                self.failed_tasks[task_id] = output.error or "验证失败"
                print(f"  [失败] {output.error or '验证失败'}\n")

        # 执行摘要
        print("=== 执行摘要 ===")
        print(f"完成: {len(self.completed_tasks)}/{len(task_tree)}")
        if self.failed_tasks:
            print(f"失败: {list(self.failed_tasks.keys())}")
        else:
            print("全部任务成功完成")

        return {
            "completed": list(self.completed_tasks),
            "failed": self.failed_tasks,
            "total": len(task_tree)
        }


# 使用示例
def demo():
    """演示带反馈回路的任务执行"""

    # 模拟任务函数
    def design_db():
        # 模拟数据库设计任务
        return {
            "success": True,
            "data": {
                "tables": [
                    {"name": "users", "columns": ["id", "username", "email"]},
                    {"name": "articles", "columns": ["id", "title", "content", "author_id"]}
                ]
            }
        }

    def implement_auth():
        # 模拟用户认证实现
        return {
            "success": True,
            "data": {
                "apis": ["/api/auth/login", "/api/auth/register", "/api/auth/logout"]
            }
        }

    def implement_article():
        # 模拟文章功能实现
        return {
            "success": True,
            "data": {
                "apis": ["/api/articles", "/api/articles/:id"]
            }
        }

    def implement_ui():
        # 模拟前端界面实现
        return {
            "success": True,
            "data": {
                "pages": ["/login", "/register", "/articles"]
            }
        }

    def test_integration():
        # 模拟集成测试
        return {
            "success": True,
            "data": {
                "test_results": {"passed": 42, "failed": 0}
            }
        }

    task_functions = {
        "design_db": design_db,
        "implement_auth": implement_auth,
        "implement_article": implement_article,
        "implement_ui": implement_ui,
        "test_integration": test_integration
    }

    decomposer = TaskDecomposer()
    result = decomposer.run_with_feedback_loop("开发博客系统", task_functions)

    print(f"\n=== 最终结果 ===")
    print(json.dumps(result, indent=2))


# 执行演示
demo()