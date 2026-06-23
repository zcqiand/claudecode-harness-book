## 敏感文件保护

### 只读文件（禁止修改）
- `data/player_save.json` —— 玩家存档，只读，禁止任何修改
- `config/auth.yaml` —— 认证配置，只读，修改需要双人审核

### 受限修改文件（需要确认）
- `config/game_balance.yaml` —— 游戏平衡配置，修改前需展示内容并确认
- `data/world_state.json` —— 世界状态，修改前需备份

### 修改前必须备份
- `config/*.yaml` —— 所有配置文件修改前必须创建备份副本
- `data/*.json` —— 所有数据文件修改前必须创建备份副本