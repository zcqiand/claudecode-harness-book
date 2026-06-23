"""
检查点与会话恢复系统
实现跨会话的任务状态持久化
"""

import json
import time
import uuid
import hashlib
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional, Any, Callable
from enum import Enum
import pickle


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass
class StepOutput:
    """步骤输出"""
    step_id: str
    output_data: dict
    validation_result: bool = True
    error_message: Optional[str] = None
    timestamp: float = field(default_factory=time.time)


@dataclass
class Checkpoint:
    """
    检查点数据
    
    包含恢复任务执行所需的全部状态信息
    """
    checkpoint_id: str
    task_id: str
    step_index: int  # 在第几个步骤后保存
    timestamp: float
    
    # 任务级别状态
    task_name: str
    task_status: str
    
    # 上下文快照
    context_snapshot: dict
    
    # 步骤输出记录
    completed_steps: list[dict]
    
    # 元数据
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            "checkpoint_id": self.checkpoint_id,
            "task_id": self.task_id,
            "step_index": self.step_index,
            "timestamp": self.timestamp,
            "task_name": self.task_name,
            "task_status": self.task_status,
            "context_snapshot": self.context_snapshot,
            "completed_steps": self.completed_steps,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Checkpoint":
        """从字典反序列化"""
        return cls(
            checkpoint_id=data["checkpoint_id"],
            task_id=data["task_id"],
            step_index=data["step_index"],
            timestamp=data["timestamp"],
            task_name=data["task_name"],
            task_status=data["task_status"],
            context_snapshot=data["context_snapshot"],
            completed_steps=data["completed_steps"],
            metadata=data.get("metadata", {})
        )

    def get_checksum(self) -> str:
        """计算检查点的校验和，用于验证完整性"""
        data_str = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.md5(data_str.encode()).hexdigest()


class CheckpointManager:
    """
    检查点管理器
    
    负责检查点的创建、保存、加载和验证
    """

    def __init__(self, checkpoint_dir: str = ".checkpoints"):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(exist_ok=True)
        self.current_checkpoint: Optional[Checkpoint] = None
        self.task_id: Optional[str] = None

    def create_checkpoint(
        self,
        task_id: str,
        task_name: str,
        task_status: str,
        context_snapshot: dict,
        completed_steps: list[dict],
        step_index: int,
        metadata: Optional[dict] = None
    ) -> Checkpoint:
        """
        创建新的检查点
        
        Args:
            task_id: 任务ID
            task_name: 任务名称
            task_status: 当前任务状态
            context_snapshot: 上下文快照
            completed_steps: 已完成步骤的输出列表
            step_index: 当前步骤索引
            metadata: 元数据
            
        Returns:
            创建的检查点对象
        """
        checkpoint_id = f"cp_{task_id}_{int(time.time())}_{uuid.uuid4().hex[:8]}"
        
        checkpoint = Checkpoint(
            checkpoint_id=checkpoint_id,
            task_id=task_id,
            step_index=step_index,
            timestamp=time.time(),
            task_name=task_name,
            task_status=task_status,
            context_snapshot=context_snapshot,
            completed_steps=completed_steps,
            metadata=metadata or {}
        )
        
        self.current_checkpoint = checkpoint
        self.task_id = task_id
        
        return checkpoint

    def save_checkpoint(self, checkpoint: Checkpoint) -> str:
        """
        保存检查点到磁盘
        
        Returns:
            检查点文件路径
        """
        checkpoint_path = self.checkpoint_dir / f"{checkpoint.checkpoint_id}.json"
        
        # 添加校验和
        checkpoint_data = checkpoint.to_dict()
        checkpoint_data["checksum"] = checkpoint.get_checksum()
        
        with open(checkpoint_path, "w", encoding="utf-8") as f:
            json.dump(checkpoint_data, f, ensure_ascii=False, indent=2)
        
        print(f"[检查点] 已保存: {checkpoint.checkpoint_id}")
        print(f"[检查点] 任务: {checkpoint.task_name}, 步骤: {checkpoint.step_index}")
        
        # 同时保存最新的检查点引用
        latest_link = self.checkpoint_dir / f"latest_{checkpoint.task_id}"
        with open(latest_link, "w", encoding="utf-8") as f:
            json.dump({"checkpoint_id": checkpoint.checkpoint_id}, f)
        
        return str(checkpoint_path)

    def load_checkpoint(self, checkpoint_id: str) -> Optional[Checkpoint]:
        """
        从磁盘加载检查点
        
        Args:
            checkpoint_id: 检查点ID
            
        Returns:
            检查点对象，如果不存在返回None
        """
        checkpoint_path = self.checkpoint_dir / f"{checkpoint_id}.json"
        
        if not checkpoint_path.exists():
            print(f"[错误] 检查点文件不存在: {checkpoint_id}")
            return None
        
        with open(checkpoint_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # 验证校验和
        stored_checksum = data.pop("checksum", None)
        checkpoint = Checkpoint.from_dict(data)
        actual_checksum = checkpoint.get_checksum()
        
        if stored_checksum and stored_checksum != actual_checksum:
            print(f"[警告] 检查点校验和不匹配，数据可能被篡改或损坏")
            # 仍然返回检查点，但给出警告
        
        print(f"[检查点] 已加载: {checkpoint.checkpoint_id}")
        print(f"[检查点] 任务: {checkpoint.task_name}, 步骤: {checkpoint.step_index}")
        
        self.current_checkpoint = checkpoint
        return checkpoint

    def get_latest_checkpoint(self, task_id: str) -> Optional[Checkpoint]:
        """
        获取任务的最新检查点
        
        Args:
            task_id: 任务ID
            
        Returns:
            最新检查点对象
        """
        latest_link = self.checkpoint_dir / f"latest_{task_id}"
        
        if not latest_link.exists():
            return None
        
        with open(latest_link, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        return self.load_checkpoint(data["checkpoint_id"])

    def list_checkpoints(self, task_id: Optional[str] = None) -> list[Checkpoint]:
        """
        列出所有检查点
        
        Args:
            task_id: 如果指定，只列出该任务的检查点
        """
        checkpoints = []
        
        pattern = f"cp_{task_id}_*.json" if task_id else "cp_*.json"
        
        for cp_file in self.checkpoint_dir.glob(pattern):
            if cp_file.stem.startswith("latest_"):
                continue
            
            try:
                with open(cp_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    checkpoints.append(Checkpoint.from_dict(data))
            except Exception as e:
                print(f"[警告] 无法读取检查点文件 {cp_file}: {e}")
        
        return sorted(checkpoints, key=lambda cp: cp.timestamp, reverse=True)


class SessionRecoveryManager:
    """
    会话恢复管理器
    
    管理跨会话的任务恢复
    """

    def __init__(self, checkpoint_manager: CheckpointManager):
        self.checkpoint_manager = checkpoint_manager
        self.recovery_history: list[dict] = []

    def prepare_recovery(
        self,
        task_id: str,
        context_loader: Callable[[dict], Any]
    ) -> Optional[dict]:
        """
        准备恢复任务
        
        Args:
            task_id: 任务ID
            context_loader: 上下文加载器函数，用于从快照恢复上下文
            
        Returns:
            恢复上下文，如果无法恢复返回None
        """
        # 获取最新检查点
        checkpoint = self.checkpoint_manager.get_latest_checkpoint(task_id)
        
        if not checkpoint:
            print(f"[恢复] 找不到任务 {task_id} 的检查点，需要开始新任务")
            return None
        
        # 验证检查点完整性
        if checkpoint.task_status == TaskStatus.FAILED.value:
            print(f"[警告] 上次任务执行失败，需要先解决问题")
        
        # 记录恢复历史
        self.recovery_history.append({
            "task_id": task_id,
            "checkpoint_id": checkpoint.checkpoint_id,
            "timestamp": time.time(),
            "step_index": checkpoint.step_index
        })
        
        # 构建恢复上下文
        recovery_context = {
            "task_id": task_id,
            "task_name": checkpoint.task_name,
            "task_status": checkpoint.task_status,
            "step_index": checkpoint.step_index,
            "completed_steps": checkpoint.completed_steps,
            "context_snapshot": checkpoint.context_snapshot
        }
        
        print(f"[恢复] 已准备恢复: {task_id}")
        print(f"[恢复] 检查点: {checkpoint.checkpoint_id}")
        print(f"[恢复] 从步骤 {checkpoint.step_index} 继续")
        
        return recovery_context

    def get_recovery_summary(self) -> dict:
        """获取恢复摘要"""
        return {
            "total_recoveries": len(self.recovery_history),
            "recent_recoveries": self.recovery_history[-5:] if self.recovery_history else []
        }


# 使用示例：跨会话任务恢复演示
def demo_session_recovery():
    """演示跨会话任务恢复流程"""
    
    print("=" * 60)
    print("跨会话任务恢复演示")
    print("=" * 60)
    
    # 初始化检查点管理器
    manager = CheckpointManager(".checkpoints")
    recovery_manager = SessionRecoveryManager(manager)
    
    task_id = "rpg_tavern_feature"
    task_name = "开发酒馆任务功能"
    
    # === 模拟第一次会话：任务执行到一半 ===
    print("\n=== 第一次会话：执行任务 ===")
    
    # 步骤1：设计数据库
    step1_output = {
        "step_id": "step_1",
        "step_name": "设计数据库",
        "output": {
            "tables": ["npcs", "quests", "quest_rewards"]
        }
    }
    
    # 步骤2：实现NPC服务
    step2_output = {
        "step_id": "step_2",
        "step_name": "实现NPC服务",
        "output": {
            "apis": ["/api/npcs", "/api/npcs/:id"]
        }
    }
    
    # 步骤3：实现任务系统（当前步骤）
    step3_output = {
        "step_id": "step_3",
        "step_name": "实现任务系统",
        "output": {
            "apis": ["/api/quests", "/api/quests/:id/accept"]
        },
        "status": "running"
    }
    
    completed_steps = [step1_output, step2_output]
    
    # 当前上下文快照
    context_snapshot = {
        "project_name": "RPG游戏后端",
        "language": "Python",
        "framework": "Flask",
        "database": "SQLite",
        "current_file": "src/services/quest_service.py",
        "current_progress": "正在实现quest_service.py中的接受任务API"
    }
    
    # 创建检查点（在步骤3执行中）
    checkpoint = manager.create_checkpoint(
        task_id=task_id,
        task_name=task_name,
        task_status=TaskStatus.RUNNING.value,
        context_snapshot=context_snapshot,
        completed_steps=completed_steps,
        step_index=3,
        metadata={"session_id": "session_001", "last_modified": "2026-06-15"}
    )
    
    manager.save_checkpoint(checkpoint)
    
    # === 模拟会话中断 ===
    print("\n=== 会话中断 ===")
    print("用户关闭Claude Code，会话结束")
    
    # === 模拟第二次会话：恢复任务 ===
    print("\n=== 第二次会话：恢复任务 ===")
    
    # 准备恢复
    recovery_context = recovery_manager.prepare_recovery(task_id, lambda x: x)
    
    if recovery_context:
        print(f"\n恢复上下文:")
        print(f"  任务名称: {recovery_context['task_name']}")
        print(f"  起始步骤: {recovery_context['step_index']}")
        print(f"  已完成步骤数: {len(recovery_context['completed_steps'])}")
        print(f"  项目: {recovery_context['context_snapshot']['project_name']}")
        print(f"  当前文件: {recovery_context['context_snapshot']['current_file']}")
        
        print(f"\n已完成步骤:")
        for step in recovery_context['completed_steps']:
            print(f"  - {step['step_name']}: {list(step['output'].keys())}")
        
        print(f"\n下一步: 继续实现 {recovery_context['context_snapshot']['current_progress']}")
    
    # 显示恢复摘要
    print(f"\n恢复摘要:")
    summary = recovery_manager.get_recovery_summary()
    print(f"  总恢复次数: {summary['total_recoveries']}")
    
    # === 列出所有检查点 ===
    print("\n=== 检查点列表 ===")
    all_checkpoints = manager.list_checkpoints(task_id)
    for cp in all_checkpoints:
        from datetime import datetime
        time_str = datetime.fromtimestamp(cp.timestamp).strftime("%Y-%m-%d %H:%M:%S")
        print(f"  {cp.checkpoint_id} | {time_str} | "
              f"{cp.task_name} | 步骤{cp.step_index}")


# 执行演示
if __name__ == "__main__":
    demo_session_recovery()