import json
import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass

@dataclass
class BattleError:
    """战斗错误记录"""
    timestamp: float
    skill_name: str
    expected_damage: float
    actual_damage: float
    error_type: str
    context: Dict[str, Any]

class RPGBattleDebugger:
    """RPG战斗调试器"""
    
    def __init__(self):
        self.errors: List[BattleError] = []
        self.checkpoints: List[Dict] = []
        self.retry_counts: Dict[str, int] = {}
    
    def record_error(self, skill_name: str, expected: float, actual: float, 
                     error_type: str, context: Dict[str, Any]):
        """记录错误"""
        error = BattleError(
            timestamp=time.time(),
            skill_name=skill_name,
            expected_damage=expected,
            actual_damage=actual,
            error_type=error_type,
            context=context.copy()
        )
        self.errors.append(error)
        print(f"[ERROR] {skill_name}: expected {expected}, got {actual}")
        print(f"        Error type: {error_type}")
        print(f"        Context: {context}")
    
    def create_checkpoint(self, name: str, state: Dict[str, Any]):
        """创建检查点"""
        checkpoint = {
            "name": name,
            "timestamp": time.time(),
            "state": state.copy()
        }
        self.checkpoints.append(checkpoint)
        print(f"[CHECKPOINT] Created: {name}")
    
    def restore_checkpoint(self, name: str) -> Optional[Dict[str, Any]]:
        """恢复到检查点"""
        for cp in self.checkpoints:
            if cp["name"] == name:
                print(f"[RESTORE] Restoring to: {name}")
                return cp["state"].copy()
        print(f"[RESTORE] Checkpoint not found: {name}")
        return None
    
    def analyze_errors(self) -> Dict[str, Any]:
        """分析错误模式"""
        if not self.errors:
            return {"pattern": "no_errors", "recommendation": "No errors detected"}
        
        error_types = {}
        for e in self.errors:
            error_types[e.error_type] = error_types.get(e.error_type, 0) + 1
        
        most_common = max(error_types.items(), key=lambda x: x[1])
        
        analysis = {
            "total_errors": len(self.errors),
            "error_types": error_types,
            "most_common_error": most_common[0],
            "recommendation": self._get_recommendation(most_common[0])
        }
        
        return analysis
    
    def _get_recommendation(self, error_type: str) -> str:
        """根据错误类型获取建议"""
        recommendations = {
            "context_pollution": "Rollback to clean state, re-analyze with fresh context",
            "calculation_error": "Review skill damage calculation formula",
            "data_inconsistency": "Check data synchronization between modules",
            "random_factor": "Review random number generation and variance settings"
        }
        return recommendations.get(error_type, "Unknown error type, manual investigation required")


# 模拟战斗数值配置
BATTLE_CONFIG = {
    "player": {
        "name": "Hero",
        "level": 15,
        "magic_power": 100
    },
    "skills": {
        "fireball": {
            "base_damage": 80,
            "magic_power_scale": 1.5,
            "critical_multiplier": 2.0,
            "critical_chance": 0.2
        }
    },
    "enemy": {
        "name": "Goblin",
        "hp": 200,
        "defense": 30
    }
}

def calculate_skill_damage(skill_name: str, player: Dict, enemy: Dict) -> float:
    """计算技能伤害"""
    skill = BATTLE_CONFIG["skills"][skill_name]
    
    # 基础伤害
    base_damage = skill["base_damage"]
    
    # 魔法攻击力加成
    magic_power = player.get("magic_power", 0)
    power_bonus = magic_power * skill["magic_power_scale"]
    
    # 敌人防御力减伤
    defense = enemy.get("defense", 0)
    
    # 计算最终伤害
    raw_damage = base_damage + power_bonus - defense
    
    # 暴击判定
    import random
    is_critical = random.random() < skill["critical_chance"]
    if is_critical:
        raw_damage *= skill["critical_multiplier"]
    
    return max(0, raw_damage)


# 调试过程演示
if __name__ == "__main__":
    debugger = RPGBattleDebugger()
    
    print("=== RPG战斗数值调试过程 ===\n")
    
    # Step 1: 创建初始检查点
    print("Step 1: 创建初始检查点")
    debugger.create_checkpoint("clean_state", BATTLE_CONFIG.copy())
    
    # Step 2: 模拟上下文污染（配置被错误修改）
    print("\nStep 2: 模拟上下文污染场景")
    polluted_config = BATTLE_CONFIG.copy()
    polluted_config["skills"]["fireball"]["magic_power_scale"] = 3.5  # 错误：应该是1.5
    polluted_config["skills"]["fireball"]["critical_chance"] = 0.8   # 错误：应该是0.2
    
    # Step 3: 复现错误
    print("\nStep 3: 复现错误")
    player = polluted_config["player"]
    enemy = polluted_config["enemy"]
    
    expected_damage = 80 + 100 * 1.5 - 30  # 正常情况下的伤害
    print(f"Expected damage (normal config): {expected_damage}")
    
    damages = []
    for i in range(10):
        damage = calculate_skill_damage("fireball", player, enemy)
        damages.append(damage)
        
        # 检查是否有异常值
        if damage > 200:  # 异常高伤害
            debugger.record_error(
                "fireball",
                expected=expected_damage,
                actual=damage,
                error_type="context_pollution",
                context={"iteration": i, "config": polluted_config["skills"]["fireball"]}
            )
    
    print(f"Damage range: {min(damages):.1f} - {max(damages):.1f}")
    
    # Step 4: 分析错误
    print("\nStep 4: 分析错误模式")
    analysis = debugger.analyze_errors()
    print(f"Analysis result: {analysis}")
    
    # Step 5: 决策：使用哪种恢复策略
    print("\nStep 5: 选择恢复策略")
    print("Based on analysis: context_pollution error")
    print("Strategy: Rollback to clean state")
    
    # Step 6: 执行回滚
    print("\nStep 6: 执行回滚")
    clean_config = debugger.restore_checkpoint("clean_state")
    
    # Step 7: 验证修复
    print("\nStep 7: 验证修复")
    player_clean = clean_config["player"]
    enemy_clean = clean_config["enemy"]
    
    damages_clean = []
    for i in range(10):
        damage = calculate_skill_damage("fireball", player_clean, enemy_clean)
        damages_clean.append(damage)
    
    print(f"Damage range after fix: {min(damages_clean):.1f} - {max(damages_clean):.1f}")
    
    # 检查是否还有异常
    has_anomaly = any(d > 150 for d in damages_clean)
    if not has_anomaly:
        print("\n[PASS] Damage values are within expected range")
    else:
        print("\n[FAIL] Still has anomalies, need further investigation")