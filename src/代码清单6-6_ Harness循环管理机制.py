"""
Harness循环管理机制
演示如何控制Query Loop的运行
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
import json
import time


class LoopControlSignal(Enum):
    """循环控制信号"""
    CONTINUE = "continue"
    STOP_SUCCESS = "stop_success"
    STOP_MAX_ITERATIONS = "stop_max_iterations"
    STOP_RESOURCE_EXHAUSTED = "stop_resource_exhausted"
    STOP_ERROR = "stop_error"


@dataclass
class LoopMetrics:
    """循环指标"""
    iteration: int = 0
    token_used: int = 0
    time_elapsed: float = 0.0
    checkpoints_reached: int = 0


@dataclass
class HarnessConfig:
    """Harness配置"""
    max_iterations: int = 20
    max_tokens: int = 100000
    max_time_seconds: float = 300.0
    checkpoint_frequency: int = 5


@dataclass
class Checkpoint:
    """检查点"""
    iteration: int
    timestamp: float
    context_snapshot: str
    metrics: LoopMetrics


class HarnessLoopController:
    """
    Harness循环控制器
    管理Query Loop的运行，防止无限循环和资源耗尽
    """

    def __init__(self, config: HarnessConfig):
        self.config = config
        self.metrics = LoopMetrics()
        self.checkpoints: list[Checkpoint] = []
        self.start_time: Optional[float] = None

    def start(self):
        """开始循环"""
        self.start_time = time.time()
        print(f"[Harness] 循环开始")
        print(f"  最大迭代: {self.config.max_iterations}")
        print(f"  Token预算: {self.config.max_tokens}")
        print(f"  时间限制: {self.config.max_time_seconds}秒")

    def should_continue(self) -> tuple[bool, LoopControlSignal]:
        """检查是否应该继续循环"""
        if self.metrics.iteration >= self.config.max_iterations:
            return False, LoopControlSignal.STOP_MAX_ITERATIONS

        if self.metrics.token_used >= self.config.max_tokens:
            return False, LoopControlSignal.STOP_RESOURCE_EXHAUSTED

        if self.start_time:
            elapsed = time.time() - self.start_time
            if elapsed >= self.config.max_time_seconds:
                return False, LoopControlSignal.STOP_RESOURCE_EXHAUSTED

        return True, LoopControlSignal.CONTINUE

    def on_iteration_complete(self, iteration_output: str, token_cost: int):
        """每次迭代完成时调用"""
        self.metrics.iteration += 1
        self.metrics.token_used += token_cost

        if self.start_time:
            self.metrics.time_elapsed = time.time() - self.start_time

        print(f"[Harness] 迭代 {self.metrics.iteration} 完成")
        print(f"  Token消耗: {token_cost} (总计: {self.metrics.token_used})")
        print(f"  已用时间: {self.metrics.time_elapsed:.1f}秒")

        if self.metrics.iteration % self.config.checkpoint_frequency == 0:
            self.save_checkpoint(iteration_output)

        should_cont, signal = self.should_continue()

        if not should_cont:
            print(f"[Harness] 循环终止: {signal.value}")

        return should_cont, signal

    def save_checkpoint(self, context_snapshot: str):
        """保存检查点"""
        checkpoint = Checkpoint(
            iteration=self.metrics.iteration,
            timestamp=time.time(),
            context_snapshot=context_snapshot,
            metrics=LoopMetrics(
                iteration=self.metrics.iteration,
                token_used=self.metrics.token_used,
                time_elapsed=self.metrics.time_elapsed,
                checkpoints_reached=len(self.checkpoints) + 1
            )
        )
        self.checkpoints.append(checkpoint)
        self.metrics.checkpoints_reached = len(self.checkpoints)
        print(f"[Harness] 检查点已保存 (迭代 {checkpoint.iteration})")

    def get_last_checkpoint(self) -> Optional[Checkpoint]:
        """获取最近一个检查点"""
        if self.checkpoints:
            return self.checkpoints[-1]
        return None

    def get_summary(self) -> dict:
        """获取循环执行摘要"""
        return {
            "total_iterations": self.metrics.iteration,
            "total_tokens": self.metrics.token_used,
            "total_time": self.metrics.time_elapsed,
            "checkpoints_saved": len(self.checkpoints),
            "last_checkpoint": self.get_last_checkpoint().iteration if self.checkpoints else None
        }


config = HarnessConfig(
    max_iterations=10,
    max_tokens=50000,
    max_time_seconds=60.0,
    checkpoint_frequency=3
)

controller = HarnessLoopController(config)
controller.start()

for i in range(12):
    output = f"[迭代 {i+1}] 执行中..."
    token_cost = 5000 + i * 500
    should_cont, signal = controller.on_iteration_complete(output, token_cost)
    if not should_cont:
        break

summary = controller.get_summary()
print(f"\n=== 执行摘要 ===")
print(json.dumps(summary, indent=2, default=str))