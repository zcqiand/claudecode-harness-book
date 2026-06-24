## 危险操作

以下操作需要用户二次确认（已在 `.claude/settings.json` 的 Hooks 中配置）：

- 删除 `~/.text-adventure-rpg/saves/` 下任何存档
- 修改 `data/` 下任何 JSON 文件
- 修改 `engine.py` 的核心战斗循环逻辑