"""
多文件一致性检查脚本
验证RPG游戏中酒馆任务功能的相关文件是否一致
"""

import json
from pathlib import Path


class ConsistencyChecker:
    """多文件一致性检查器"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.errors = []
        self.warnings = []
    
    def load_json(self, filename: str) -> dict:
        """加载JSON文件"""
        filepath = self.data_dir / filename
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            self.errors.append(f"文件不存在: {filepath}")
            return {}
        except json.JSONDecodeError as e:
            self.errors.append(f"JSON解析错误 {filepath}: {e}")
            return {}
    
    def check_scenes_npc_reference(self):
        """检查scenes.json中的NPC引用是否在npcs.json中有定义"""
        scenes = self.load_json("scenes.json")
        npcs = self.load_json("npcs.json")
        
        # 获取所有定义的NPC ID
        defined_npc_ids = set(npcs.get("npcs", {}).keys())
        
        # 检查所有场景中引用的NPC ID
        for scene_name, scene_data in scenes.get("scenes", {}).items():
            for npc_id in scene_data.get("npcs", []):
                if npc_id not in defined_npc_ids:
                    self.errors.append(
                        f"场景'{scene_name}'引用的NPC '{npc_id}'在npcs.json中未定义"
                    )
    
    def check_items_definition(self):
        """检查items.json中的物品定义完整性"""
        items = self.load_json("items.json")
        
        required_fields = ["id", "name", "type"]
        
        for item_name, item_data in items.get("items", {}).items():
            for field in required_fields:
                if field not in item_data:
                    self.errors.append(
                        f"物品'{item_name}'缺少必需字段: {field}"
                    )
    
    def check_npc_quest_reference(self):
        """检查NPC的quest_ids引用的任务是否已定义"""
        npcs = self.load_json("npcs.json")
        
        # 假设任务定义在quests.json中
        quests = self.load_json("quests.json")
        defined_quest_ids = set(quests.get("quests", {}).keys()) if quests else set()
        
        for npc_id, npc_data in npcs.get("npcs", {}).items():
            for quest_id in npc_data.get("quest_ids", []):
                if defined_quest_ids and quest_id not in defined_quest_ids:
                    self.warnings.append(
                        f"NPC'{npc_id}'引用的任务'{quest_id}'在quests.json中未定义"
                    )
    
    def run_all_checks(self):
        """运行所有检查"""
        self.errors = []
        self.warnings = []
        
        self.check_scenes_npc_reference()
        self.check_items_definition()
        self.check_npc_quest_reference()
        
        return {
            "passed": len(self.errors) == 0,
            "errors": self.errors,
            "warnings": self.warnings
        }
    
    def print_report(self):
        """打印检查报告"""
        result = self.run_all_checks()
        
        print("=" * 50)
        print("多文件一致性检查报告")
        print("=" * 50)
        
        if result["passed"]:
            print("✓ 所有检查通过")
        else:
            print(f"✗ 发现 {len(result['errors'])} 个错误:")
            for error in result["errors"]:
                print(f"  - {error}")
        
        if result["warnings"]:
            print(f"⚠ 发现 {len(result['warnings'])} 个警告:")
            for warning in result["warnings"]:
                print(f"  - {warning}")
        
        print("=" * 50)
        return result


if __name__ == "__main__":
    checker = ConsistencyChecker("data")
    checker.print_report()