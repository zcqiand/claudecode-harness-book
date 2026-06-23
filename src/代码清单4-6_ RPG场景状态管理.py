"""
RPG游戏场景状态管理
演示上下文注入的核心机制
"""

import json
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class PlayerState:
    """玩家状态（全局上下文）"""
    name: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    inventory: List[str]
    gold: int
    current_scene: str


@dataclass
class SceneState:
    """场景状态（按需加载）"""
    scene_id: str
    name: str
    description: str
    exits: List[str]
    items: List[str]
    enemies: List[str]


class RPGStateManager:
    """
    RPG状态管理器
    模拟上下文注入的场景切换机制
    """

    def __init__(self):
        self.player_state = PlayerState(
            name="勇者",
            hp=100,
            max_hp=100,
            attack=15,
            defense=10,
            inventory=["铁剑", "治疗药水"],
            gold=100
        )
        self.scenes: Dict[str, SceneState] = {}
        self.current_scene_state: Optional[SceneState] = None
        self._init_scenes()

    def _init_scenes(self):
        """初始化所有场景"""
        self.scenes = {
            "新手村": SceneState(
                scene_id="newbie_village",
                name="新手村",
                description="宁静的小村庄，周围是茂密的森林",
                exits=["森林", "酒馆"],
                items=["木盾牌"],
                enemies=[]
            ),
            "森林": SceneState(
                scene_id="forest",
                name="森林",
                description="阴森的森林深处，有哥布林出没",
                exits=["新手村", "洞穴"],
                items=["治疗草药"],
                enemies=["哥布林"]
            ),
            "酒馆": SceneState(
                scene_id="tavern",
                name="酒馆",
                description="热闹的酒馆，是冒险者交流信息的场所",
                exits=["新手村"],
                items=[],
                enemies=[]
            ),
            "洞穴": SceneState(
                scene_id="cave",
                name="洞穴",
                description="黑暗的洞穴深处，有宝藏的传说",
                exits=["森林"],
                items=["金币x50"],
                enemies=["史莱姆王"]
            )
        }

    def enter_scene(self, scene_name: str) -> dict:
        """
        进入新场景（上下文切换）
        
        这模拟了AI上下文注入的核心机制：
        1. 保存当前任务状态（玩家状态保持）
        2. 加载新场景状态（新场景信息）
        3. 组合全局+局部上下文（返回完整上下文）
        """
        if scene_name not in self.scenes:
            return {"error": f"场景'{scene_name}'不存在"}

        # 加载新场景状态（按需加载）
        self.current_scene_state = self.scenes[scene_name]
        self.player_state.current_scene = scene_name

        # 构建当前上下文的完整快照
        context_snapshot = {
            # 全局上下文（始终保持）
            "player": asdict(self.player_state),
            # 局部上下文（当前场景）
            "scene": asdict(self.current_scene_state),
            # 组合上下文（给AI看的）
            "full_context": self._build_context_snapshot()
        }

        return context_snapshot

    def _build_context_snapshot(self) -> str:
        """
        构建完整的上下文快照
        这是注入给AI的上下文内容
        """
        player = self.player_state
        scene = self.current_scene_state

        return f"""
=== 当前全局状态 ===
玩家：{player.name}
HP：{player.hp}/{player.max_hp}
攻击力：{player.attack}
防御力：{player.defense}
物品栏：{', '.join(player.inventory)}
金币：{player.gold}

=== 当前场景：{scene.name} ===
{scene.description}

可用出口：{', '.join(scene.exits)}
场景物品：{', '.join(scene.items) if scene.items else '无'}
敌人：{', '.join(scene.enemies) if scene.enemies else '无'}
"""

    def use_item(self, item_name: str) -> dict:
        """使用物品（上下文修改）"""
        if item_name not in self.player_state.inventory:
            return {"success": False, "message": f"物品'{item_name}'不在物品栏中"}

        # 从物品栏移除
        self.player_state.inventory.remove(item_name)

        # 应用物品效果
        if item_name == "治疗药水":
            heal_amount = 30
            self.player_state.hp = min(
                self.player_state.hp + heal_amount,
                self.player_state.max_hp
            )
            return {
                "success": True,
                "message": f"使用了{item_name}，恢复了{heal_amount}HP",
                "current_hp": self.player_state.hp
            }

        return {"success": True, "message": f"使用了{item_name}"}

    def get_context_for_ai(self) -> str:
        """
        获取当前上下文（供AI使用）
        这是上下文注入的核心方法
        """
        return self._build_context_snapshot()


# 使用示例
manager = RPGStateManager()

print("=== 场景：新手村 ===")
context1 = manager.enter_scene("新手村")
print(context1["full_context"])

print("\n=== 场景切换：森林 ===")
context2 = manager.enter_scene("森林")
print(context2["full_context"])

print("\n=== AI看到的上下文 ===")
ai_context = manager.get_context_for_ai()
print(ai_context)