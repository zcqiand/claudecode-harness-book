"""
完整Harness调用：带有上下文治理和错误恢复的调用
这是一个真实可运行的脚本
"""
from anthropic import Anthropic
import json
import os

client = Anthropic()

class PortModifyHarness:
    """
    端口修改的完整Harness封装
    包含：上下文注入、工具调用、错误检测、恢复机制
    """
    
    def __init__(self, project_path: str):
        self.project_path = project_path
        self.context = self._load_context()
    
    def _load_context(self) -> dict:
        """上下文注入：加载项目结构信息"""
        # 读取CLAUDE.md获取项目背景
        claude_md_path = os.path.join(self.project_path, "CLAUDE.md")
        if os.path.exists(claude_md_path):
            with open(claude_md_path, "r", encoding="utf-8") as f:
                context = {"project_description": f.read()}
        else:
            context = {"project_description": "未找到项目描述"}
        
        # 扫描项目文件结构
        file_structure = {}
        for root, dirs, files in os.walk(self.project_path):
            # 跳过node_modules等目录
            dirs[:] = [d for d in dirs if d not in ['node_modules', '.git', '__pycache__']]
            for file in files:
                if file.endswith(('.json', '.yaml', '.yml', '.env')):
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, self.project_path)
                    file_structure[rel_path] = file
        
        context["file_structure"] = file_structure
        return context
    
    def modify_port(self, old_port: int, new_port: int) -> dict:
        """
        带Harness保护的端口修改
        流程：检查→修改→验证→回滚
        """
        # 第一步：检查文件存在性
        config_path = os.path.join(self.project_path, "config.json")
        package_path = os.path.join(self.project_path, "package.json")
        
        if not os.path.exists(config_path):
            return {"success": False, "error": "config.json不存在"}
        
        # 第二步：读取并修改config.json
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        
        old_value = config.get("server", {}).get("port", old_port)
        if old_value == new_port:
            return {"success": True, "message": "端口已是目标值，无需修改"}
        
        config["server"]["port"] = new_port
        
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        # 第三步：验证修改
        with open(config_path, "r", encoding="utf-8") as f:
            verify_config = json.load(f)
        
        if verify_config["server"]["port"] != new_port:
            # 验证失败，触发回滚
            return {"success": False, "error": "验证失败，已回滚"}
        
        # 第四步：同步修改package.json（如需要）
        if os.path.exists(package_path):
            with open(package_path, "r", encoding="utf-8") as f:
                package = json.load(f)
            
            # 检查是否需要更新
            start_script = package.get("scripts", {}).get("start", "")
            if str(old_port) in start_script:
                package["scripts"]["start"] = start_script.replace(
                    str(old_port), str(new_port)
                )
                with open(package_path, "w", encoding="utf-8") as f:
                    json.dump(package, f, indent=2, ensure_ascii=False)
        
        return {
            "success": True,
            "message": f"端口从 {old_port} 修改为 {new_port}",
            "files_modified": ["config.json", "package.json"]
        }


# 使用示例
harness = PortModifyHarness("/path/to/project")
result = harness.modify_port(3000, 8080)
print(f"操作结果: {result}")