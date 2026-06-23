"""
Query Loop的核心逻辑
演示螺旋式逼近机制
"""

from dataclasses import dataclass, field
from typing import Optional, List, Callable
from enum import Enum


class LoopState(Enum):
    """循环状态"""
    RUNNING = "running"
    SUCCESS = "success"
    MAX_ITERATIONS = "max_iterations"
    RESOURCE_EXHAUSTED = "resource_exhausted"
    UNACHIEVABLE = "unachievable"


@dataclass
class LoopResult:
    """循环结果"""
    state: LoopState
    iteration_count: int
    token_used: int
    final_output: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class LoopConfig:
    """循环配置"""
    max_iterations: int = 10
    max_tokens: int = 50000
    target_accuracy: float = 0.95


class QueryLoop:
    """
    Query Loop实现
    演示Agent Loop的核心运作机制
    """

    def __init__(self, config: LoopConfig):
        self.config = config
        self.iteration = 0
        self.token_used = 0
        self.context: List[str] = []

    def add_context(self, info: str):
        """添加上下文信息"""
        self.context.append(info)

    def get_context_summary(self) -> str:
        """获取当前上下文摘要"""
        return "\n".join(self.context[-5:])

    def think(self, task: str) -> str:
        """思考阶段：理解任务、分析问题、制定计划"""
        prompt = f"""
当前任务：{task}

当前上下文：
{self.get_context_summary()}

请分析任务和上下文，制定下一步行动计划。
"""
        return f"[思考] iteration {self.iteration}: 分析中..."

    def action(self, plan: str) -> str:
        """行动阶段：执行计划"""
        return f"[行动] 执行: {plan[:50]}..."

    def verify(self, action_result: str, task: str) -> dict:
        """检查阶段：验证结果，判断是否继续循环"""
        progress = min(1.0, (self.iteration + 1) / self.config.max_iterations)
        return {
            "verified": progress >= self.config.target_accuracy,
            "progress": progress,
            "next_action": "continue" if progress < 0.9 else "success",
            "feedback": f"当前进度: {int(progress * 100)}%"
        }

    def run(self, task: str) -> LoopResult:
        """运行Query Loop"""
        print(f"开始任务: {task}")
        print(f"配置: max_iterations={self.config.max_iterations}, max_tokens={self.config.max_tokens}")

        while self.iteration < self.config.max_iterations:
            self.iteration += 1
            print(f"\n--- 第 {self.iteration} 轮循环 ---")

            thought = self.think(task)
            print(thought)
            self.add_context(thought)

            action_result = self.action(thought)
            print(action_result)
            self.add_context(action_result)

            verification = self.verify(action_result, task)
            print(f"验证结果: {verification}")
            self.add_context(f"验证: {verification}")

            if verification["next_action"] == "success":
                return LoopResult(
                    state=LoopState.SUCCESS,
                    iteration_count=self.iteration,
                    token_used=self.token_used,
                    final_output=action_result
                )

            self.token_used += 1000
            if self.token_used >= self.config.max_tokens:
                return LoopResult(
                    state=LoopState.RESOURCE_EXHAUSTED,
                    iteration_count=self.iteration,
                    token_used=self.token_used,
                    error_message="Token消耗超限"
                )

        return LoopResult(
            state=LoopState.MAX_ITERATIONS,
            iteration_count=self.iteration,
            token_used=self.token_used,
            error_message="达到最大循环次数"
        )


config = LoopConfig(max_iterations=10, max_tokens=50000)
loop = QueryLoop(config)
result = loop.run("修复用户登录模块的并发bug")

print(f"\n=== 循环结果 ===")
print(f"状态: {result.state.value}")
print(f"迭代次数: {result.iteration_count}")
print(f"Token消耗: {result.token_used}")
if result.final_output:
    print(f"最终输出: {result.final_output}")
if result.error_message:
    print(f"错误信息: {result.error_message}")