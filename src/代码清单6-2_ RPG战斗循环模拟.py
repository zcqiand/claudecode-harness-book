"""
RPG战斗循环模拟
用游戏逻辑演示Agent Loop的运作机制
"""

from dataclasses import dataclass
from enum import Enum
import random


class ActionType(Enum):
    """行动类型"""
    ATTACK = "attack"
    DEFEND = "defend"
    SKILL = "skill"
    ITEM = "item"
    FLEE = "flee"


class BattleState(Enum):
    """战斗状态"""
    IN_PROGRESS = "in_progress"
    VICTORY = "victory"
    DEFEAT = "defeat"
    FLED = "fled"


@dataclass
class Combatant:
    """战斗者"""
    name: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    skill_power: int = 0


@dataclass
class BattleLog:
    """战斗日志"""
    round_num: int
    attacker: str
    action: str
    damage: int
    defender_hp: int


class RPGBattleLoop:
    """
    RPG战斗循环
    模拟Agent Loop的运作机制
    """

    def __init__(self, player: Combatant, enemy: Combatant):
        self.player = player
        self.enemy = enemy
        self.round = 0
        self.max_rounds = 50
        self.battle_log: list[BattleLog] = []

    def calculate_damage(self, attacker: Combatant, defender: Combatant, action: ActionType) -> int:
        """计算伤害"""
        if action == ActionType.ATTACK:
            base_damage = attacker.attack * 2 - defender.defense
        elif action == ActionType.SKILL:
            base_damage = attacker.skill_power - defender.defense // 2
        else:
            base_damage = 0
        return max(1, base_damage)

    def execute_action(self, attacker: Combatant, defender: Combatant, action: ActionType) -> dict:
        """执行行动"""
        damage = self.calculate_damage(attacker, defender, action)

        if action == ActionType.ATTACK:
            action_desc = "发起普通攻击"
        elif action == ActionType.SKILL:
            action_desc = "发动技能攻击"
        elif action == ActionType.DEFEND:
            action_desc = "进行防御"
            damage = 0
        elif action == ActionType.ITEM:
            action_desc = "使用道具"
            damage = 0
        else:
            action_desc = "尝试逃跑"
            damage = 0

        defender.hp = max(0, defender.hp - damage)
        return {
            "action": action_desc,
            "damage": damage,
            "defender_hp": defender.hp
        }

    def ai_decide_action(self, player: Combatant, enemy: Combatant) -> ActionType:
        """AI决策（模拟）"""
        if player.hp < player.max_hp * 0.3:
            return random.choice([ActionType.DEFEND, ActionType.ITEM, ActionType.ATTACK])
        elif enemy.hp < enemy.max_hp * 0.3:
            return ActionType.SKILL
        else:
            return ActionType.ATTACK

    def check_battle_end(self) -> BattleState:
        """检查战斗是否结束"""
        if self.enemy.hp <= 0:
            return BattleState.VICTORY
        if self.player.hp <= 0:
            return BattleState.DEFEAT
        if self.round >= self.max_rounds:
            return BattleState.DEFEAT
        return BattleState.IN_PROGRESS

    def run_battle(self) -> dict:
        """运行完整战斗"""
        print(f"=== 战斗开始 ===")
        print(f"玩家: {self.player.name} (HP: {self.player.hp}/{self.player.max_hp})")
        print(f"敌人: {self.enemy.name} (HP: {self.enemy.hp}/{self.enemy.max_hp})")
        print()

        while self.check_battle_end() == BattleState.IN_PROGRESS:
            self.round += 1
            print(f"--- 第 {self.round} 回合 ---")

            player_action = self.ai_decide_action(self.player, self.enemy)
            player_result = self.execute_action(self.player, self.enemy, player_action)

            print(f"{self.player.name} {player_result['action']}")
            print(f"  造成 {player_result['damage']} 点伤害")
            print(f"  {self.enemy.name} 剩余HP: {player_result['defender_hp']}")

            self.battle_log.append(BattleLog(
                round_num=self.round,
                attacker=self.player.name,
                action=player_result['action'],
                damage=player_result['damage'],
                defender_hp=player_result['defender_hp']
            ))

            if self.check_battle_end() != BattleState.IN_PROGRESS:
                break

            enemy_action = ActionType.ATTACK
            enemy_result = self.execute_action(self.enemy, self.player, enemy_action)

            print(f"{self.enemy.name} {enemy_result['action']}")
            print(f"  造成 {enemy_result['damage']} 点伤害")
            print(f"  {self.player.name} 剩余HP: {enemy_result['defender_hp']}")

            if self.check_battle_end() != BattleState.IN_PROGRESS:
                break

            print()

        final_state = self.check_battle_end()
        print(f"\n=== 战斗结束 ===")
        print(f"结果: {final_state.value}")
        print(f"战斗回合数: {self.round}")

        return {
            "state": final_state,
            "total_rounds": self.round,
            "player_final_hp": self.player.hp,
            "enemy_final_hp": self.enemy.hp,
            "battle_log": self.battle_log
        }


player = Combatant(
    name="勇者",
    hp=100,
    max_hp=100,
    attack=15,
    defense=10,
    skill_power=30
)

enemy = Combatant(
    name="哥布林首领",
    hp=80,
    max_hp=80,
    attack=12,
    defense=5
)

battle = RPGBattleLoop(player, enemy)
result = battle.run_battle()