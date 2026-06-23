import json
import time
import copy
from pathlib import Path
from typing import Any, Dict, Optional, List
from dataclasses import dataclass, field
from enum import Enum

class RollbackType(Enum):
    SNAPSHOT = "snapshot"      # 快照式回滚
    INCREMENTAL = "incremental"  # 增量式回滚（类Git）

@dataclass
class StateSnapshot:
    """状态快照"""
    timestamp: float
    data: Dict[str, Any]
    description: str

@dataclass
class IncrementalChange:
    """增量变更记录（类Git的diff）"""
    timestamp: float
    path: str  # 被修改的路径
    old_value: Any  # 修改前的值
    new_value: Any  # 修改后的值
    description: str

class RollbackManager:
    """回滚管理器"""
    
    def __init__(self, storage_path: str, max_snapshots: int = 10):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.max_snapshots = max_snapshots
        
        # 快照式回滚存储
        self.snapshots: List[StateSnapshot] = []
        
        # 增量式回滚存储
        self.changes: List[IncrementalChange] = []
        
        # 当前状态
        self.current_state: Dict[str, Any] = {}
        
        self._load_state()
    
    def _load_state(self):
        """加载已保存的状态"""
        snapshots_file = self.storage_path / "snapshots.json"
        changes_file = self.storage_path / "changes.json"
        state_file = self.storage_path / "current_state.json"
        
        if snapshots_file.exists():
            with open(snapshots_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.snapshots = [StateSnapshot(**s) for s in data]
        
        if changes_file.exists():
            with open(changes_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.changes = [IncrementalChange(**c) for c in data]
        
        if state_file.exists():
            with open(state_file, 'r', encoding='utf-8') as f:
                self.current_state = json.load(f)
    
    def _save_state(self):
        """保存状态到磁盘"""
        snapshots_file = self.storage_path / "snapshots.json"
        changes_file = self.storage_path / "changes.json"
        state_file = self.storage_path / "current_state.json"
        
        with open(snapshots_file, 'w', encoding='utf-8') as f:
            json.dump([vars(s) for s in self.snapshots], f, ensure_ascii=False, indent=2)
        
        with open(changes_file, 'w', encoding='utf-8') as f:
            json.dump([vars(c) for c in self.changes], f, ensure_ascii=False, indent=2)
        
        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(self.current_state, f, ensure_ascii=False, indent=2)
    
    def checkpoint(self, description: str = ""):
        """创建检查点（快照）"""
        snapshot = StateSnapshot(
            timestamp=time.time(),
            data=copy.deepcopy(self.current_state),
            description=description or f"Checkpoint at {time.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        self.snapshots.append(snapshot)
        
        # 保持最多max_snapshots个快照
        if len(self.snapshots) > self.max_snapshots:
            self.snapshots.pop(0)
        
        self._save_state()
        return snapshot.timestamp
    
    def record_change(self, path: str, old_value: Any, new_value: Any, description: str = ""):
        """记录变更（增量式回滚用）"""
        change = IncrementalChange(
            timestamp=time.time(),
            path=path,
            old_value=copy.deepcopy(old_value),
            new_value=copy.deepcopy(new_value),
            description=description
        )
        self.changes.append(change)
    
    def update_state(self, path: str, value: Any, record_change: bool = True):
        """更新状态"""
        # 记录变更
        if record_change and path in self.current_state:
            self.record_change(path, self.current_state[path], value, "State update")
        
        # 更新状态
        keys = path.split('.')
        target = self.current_state
        for key in keys[:-1]:
            if key not in target:
                target[key] = {}
            target = target[key]
        target[keys[-1]] = copy.deepcopy(value)
        
        self._save_state()
    
    def rollback_to_snapshot(self, timestamp: Optional[float] = None) -> bool:
        """
        回滚到指定时间戳的快照
        如果timestamp为None，回滚到上一个快照
        """
        if not self.snapshots:
            print("No snapshots available for rollback")
            return False
        
        if timestamp is None:
            # 回滚到上一个快照
            snapshot = self.snapshots[-1]
        else:
            # 找到最接近指定时间戳的快照
            snapshot = None
            for s in self.snapshots:
                if s.timestamp <= timestamp:
                    if snapshot is None or s.timestamp > snapshot.timestamp:
                        snapshot = s
        
        if snapshot is None:
            print(f"No snapshot found before timestamp {timestamp}")
            return False
        
        print(f"Rolling back to snapshot: {snapshot.description}")
        self.current_state = copy.deepcopy(snapshot.data)
        self._save_state()
        return True
    
    def rollback_incremental(self, change_id: Optional[int] = None) -> bool:
        """
        回滚指定数量的增量变更
        如果change_id为None，回滚上一个变更
        """
        if not self.changes:
            print("No changes available for rollback")
            return False
        
        if change_id is None:
            # 回滚上一个变更
            change = self.changes[-1]
            change_id = len(self.changes) - 1
        else:
            change = self.changes[change_id]
        
        # 应用反向变更
        print(f"Rolling back change: {change.description}")
        
        keys = change.path.split('.')
        target = self.current_state
        for key in keys[:-1]:
            if key not in target:
                target[key] = {}
            target = target[key]
        target[keys[-1]] = copy.deepcopy(change.old_value)
        
        # 移除已回滚的变更
        self.changes = self.changes[:change_id]
        
        self._save_state()
        return True
    
    def get_history(self, limit: int = 10) -> List[Dict]:
        """获取变更历史"""
        history = []
        
        for s in self.snapshots[-limit:]:
            history.append({
                'type': 'snapshot',
                'timestamp': s.timestamp,
                'description': s.description
            })
        
        for c in self.changes[-limit:]:
            history.append({
                'type': 'change',
                'timestamp': c.timestamp,
                'path': c.path,
                'description': c.description
            })
        
        return sorted(history, key=lambda x: x['timestamp'], reverse=True)


# 使用示例
if __name__ == "__main__":
    # 创建回滚管理器
    manager = RollbackManager("./rollback_data")
    
    # 初始化状态
    manager.current_state = {
        "player": {
            "name": "Hero",
            "level": 10,
            "hp": 100,
            "attack": 25,
            "defense": 15
        },
        "game_config": {
            "difficulty": "normal",
            "enemy_scale": 1.0
        }
    }
    
    # 创建检查点
    manager.checkpoint("Initial state - after player creation")
    
    # 修改状态
    manager.update_state("player.level", 11)
    manager.update_state("game_config.difficulty", "hard")
    
    print("Current state:", json.dumps(manager.current_state, indent=2))
    
    # 回滚到上一个检查点
    print("\n--- Rolling back to last snapshot ---")
    manager.rollback_to_snapshot()
    print("State after rollback:", json.dumps(manager.current_state, indent=2))