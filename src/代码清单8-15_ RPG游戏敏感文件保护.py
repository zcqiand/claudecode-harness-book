"""
RPG游戏敏感文件保护模块
演示如何保护玩家存档等敏感数据
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional


class SensitiveFileProtection:
    """敏感文件保护器"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
        
        # 敏感文件列表
        self.sensitive_files = [
            "player_save.json",
            "world_state.json"
        ]
        
        # 只读文件列表
        self.readonly_files = [
            "player_save.json"
        ]
    
    def is_sensitive(self, filename: str) -> bool:
        """判断文件是否敏感"""
        return filename in self.sensitive_files
    
    def is_readonly(self, filename: str) -> bool:
        """判断文件是否只读"""
        return filename in self.readonly_files
    
    def backup_file(self, filename: str) -> Optional[str]:
        """备份敏感文件"""
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{filename}.{timestamp}.bak"
        backup_path = self.backup_dir / backup_name
        
        shutil.copy2(filepath, backup_path)
        return str(backup_path)
    
    def read_file(self, filename: str) -> dict:
        """安全读取文件"""
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return {}
        
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    
    def write_file(self, filename: str, data: dict, force: bool = False) -> dict:
        """
        安全写入文件
        
        对于只读文件，禁止写入
        对于敏感文件，自动备份
        """
        if self.is_readonly(filename) and not force:
            return {
                "success": False,
                "error": f"文件'{filename}'是只读文件，禁止修改"
            }
        
        if self.is_sensitive(filename):
            backup_path = self.backup_file(filename)
            if backup_path:
                print(f"已自动备份到: {backup_path}")
        
        filepath = self.data_dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return {
            "success": True,
            "file": filename
        }


# 使用示例
protection = SensitiveFileProtection("data")

# 读取玩家存档（只读文件）
player_data = protection.read_file("player_save.json")
print(f"玩家名称: {player_data.get('name', '未知')}")

# 尝试写入只读文件（会被拒绝）
result = protection.write_file("player_save.json", {"name": "新玩家"})
print(result)  # {"success": false, "error": "文件'player_save.json'是只读文件，禁止修改"}

# 写入非敏感文件（正常写入）
result = protection.write_file("tavern_menu.json", {"menu_items": ["啤酒", "烤肉"]})
print(result)  # {"success": true, "file": "tavern_menu.json"}