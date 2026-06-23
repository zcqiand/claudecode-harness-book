"""
RPG存档系统核心实现
用数据结构描述存档/读档机制
"""

import json
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional, Any
import os


@dataclass
class PlayerState:
    """玩家状态"""
    name: str
    level: int = 1
    hp: int = 100
    max_hp: int = 100
    mp: int = 50
    max_mp: int = 50
    gold: int = 0
    position: str = "新手村"
    inventory: list[str] = field(default_factory=list)
    equipment: dict[str, str] = field(default_factory=dict)
    quest_progress: dict[str, int] = field(default_factory=dict)  # quest_id -> 进度


@dataclass
class GameWorldState:
    """游戏世界状态"""
    scenes: dict[str, dict]  # 场景数据
    npcs: dict[str, dict]    # NPC数据
    items: dict[str, dict]   # 物品数据
    time_passed: int = 0     # 游戏内时间


@dataclass
class SaveData:
    """存档数据结构"""
    save_id: str
    save_name: str
    timestamp: float
    player: PlayerState
    world: GameWorldState
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """转换为字典用于序列化"""
        return {
            "save_id": self.save_id,
            "save_name": self.save_name,
            "timestamp": self.timestamp,
            "player": asdict(self.player),
            "world": {
                "scenes": self.world.scenes,
                "npcs": self.world.npcs,
                "items": self.world.items,
                "time_passed": self.world.time_passed
            },
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SaveData":
        """从字典恢复存档数据"""
        player = PlayerState(**data["player"])
        world = GameWorldState(
            scenes=data["world"]["scenes"],
            npcs=data["world"]["npcs"],
            items=data["world"]["items"],
            time_passed=data["world"]["time_passed"]
        )
        return cls(
            save_id=data["save_id"],
            save_name=data["save_name"],
            timestamp=data["timestamp"],
            player=player,
            world=world,
            metadata=data.get("metadata", {})
        )


class RPGSaveSystem:
    """
    RPG存档系统
    管理游戏状态的保存和加载
    """

    def __init__(self, save_dir: str = "saves"):
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(exist_ok=True)
        self.current_save: Optional[SaveData] = None

    def save_game(self, player: PlayerState, world: GameWorldState,
                 save_name: str = "快速存档") -> str:
        """
        保存游戏状态到存档文件
        
        Args:
            player: 玩家状态
            world: 游戏世界状态
            save_name: 存档名称
            
        Returns:
            存档文件路径
        """
        save_id = f"save_{int(time.time())}"
        
        self.current_save = SaveData(
            save_id=save_id,
            save_name=save_name,
            timestamp=time.time(),
            player=player,
            world=world,
            metadata={
                "game_version": "1.0.0",
                "play_time": world.time_passed
            }
        )
        
        save_path = self.save_dir / f"{save_id}.json"
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(self.current_save.to_dict(), f, ensure_ascii=False, indent=2)
        
        print(f"[存档] 已保存: {save_name}")
        print(f"[存档] 玩家: {player.name}, 等级: {player.level}, 位置: {player.position}")
        print(f"[存档] 金币: {player.gold}, 物品数: {len(player.inventory)}")
        
        return str(save_path)

    def load_game(self, save_id: str) -> tuple[PlayerState, GameWorldState]:
        """
        从存档文件加载游戏状态
        
        Args:
            save_id: 存档ID
            
        Returns:
            (玩家状态, 游戏世界状态)
        """
        save_path = self.save_dir / f"{save_id}.json"
        
        if not save_path.exists():
            raise FileNotFoundError(f"存档不存在: {save_id}")
        
        with open(save_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.current_save = SaveData.from_dict(data)
        
        print(f"[读档] 已加载: {self.current_save.save_name}")
        print(f"[读档] 玩家: {self.current_save.player.name}, "
              f"等级: {self.current_save.player.level}, "
              f"位置: {self.current_save.player.position}")
        
        return self.current_save.player, self.current_save.world

    def list_saves(self) -> list[SaveData]:
        """列出所有存档"""
        saves = []
        for save_file in self.save_dir.glob("save_*.json"):
            with open(save_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                saves.append(SaveData.from_dict(data))
        return sorted(saves, key=lambda s: s.timestamp, reverse=True)

    def delete_save(self, save_id: str) -> bool:
        """删除存档"""
        save_path = self.save_dir / f"{save_id}.json"
        if save_path.exists():
            save_path.unlink()
            return True
        return False


# 使用示例：RPG存档系统演示
def demo_rpg_save_system():
    """演示RPG存档系统的使用"""
    
    print("=" * 60)
    print("RPG存档系统演示")
    print("=" * 60)
    
    # 初始化存档系统
    save_system = RPGSaveSystem("saves")
    
    # 创建玩家状态
    player = PlayerState(
        name="冒险者阿杰",
        level=5,
        hp=80,
        max_hp=100,
        mp=30,
        max_mp=50,
        gold=500,
        position="酒馆",
        inventory=["铁剑", "治疗药水 x3", "藏宝图"],
        equipment={"weapon": "铁剑", "armor": "皮甲"},
        quest_progress={"main_rescue": 3, "side_gather_info": 1}
    )
    
    # 创建游戏世界状态
    world = GameWorldState(
        scenes={
            "酒馆": {"name": "酒馆", "description": "热闹的酒馆"},
            "新手村": {"name": "新手村", "description": "宁静的小村庄"}
        },
        npcs={
            "酒馆老板": {"name": "酒馆老板", "dialogue": "欢迎光临"}
        },
        items={
            "铁剑": {"name": "铁剑", "type": "weapon", "attack": 10},
            "治疗药水": {"name": "治疗药水", "type": "consumable"}
        },
        time_passed=3600  # 1小时游戏时间
    )
    
    # 第一次存档（在酒馆）
    save_path = save_system.save_game(player, world, "酒馆任务进行中")
    print(f"存档路径: {save_path}\n")
    
    # 模拟玩家继续游戏（状态变化）
    player.level += 1
    player.gold += 200
    player.position = "恶龙洞穴"
    player.inventory.append("龙鳞盾牌")
    player.quest_progress["main_rescue"] = 4
    
    # 第二次存档（准备挑战恶龙）
    save_path2 = save_system.save_game(player, world, "挑战恶龙前")
    print(f"存档路径: {save_path2}\n")
    
    # 列出所有存档
    print("=== 所有存档 ===")
    all_saves = save_system.list_saves()
    for save in all_saves:
        from datetime import datetime
        time_str = datetime.fromtimestamp(save.timestamp).strftime("%Y-%m-%d %H:%M:%S")
        print(f"  {save.save_name} | {time_str} | "
              f"{save.player.name} Lv.{save.player.level}")
    
    print()
    
    # 模拟读取第一个存档（回到酒馆状态）
    print("=== 读取存档：酒馆任务进行中 ===")
    loaded_player, loaded_world = save_system.load_game(
        all_saves[1].save_id  # 最早的存档
    )
    
    print(f"\n恢复后玩家状态:")
    print(f"  名称: {loaded_player.name}")
    print(f"  等级: {loaded_player.level}")
    print(f"  位置: {loaded_player.position}")
    print(f"  金币: {loaded_player.gold}")
    print(f"  物品: {loaded_player.inventory}")


# 执行演示
if __name__ == "__main__":
    demo_rpg_save_system()