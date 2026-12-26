## 任务：新增"老村民"NPC 与求救信物品

### 涉及文件（共3个）
1. `src/text_adventure_rpg/data/scenes/forest.json` —— 在 npcs[] 与 items[] 列表里登记新引用
2. `src/text_adventure_rpg/data/npcs/villager.json` —— 新建老村民 NPC 文件
3. `src/text_adventure_rpg/data/items/welcome_letter.json` —— 新建求救信物品文件

### 修改要求

#### 1. forest.json
- 在 `npcs` 数组追加：`"villager"`
- 在 `items` 数组追加：`"welcome_letter"`
- 不动其他字段（`id`/`name`/`description`/`exits`/`on_enter`）

#### 2. npcs/villager.json（新建）
按 npcs/goblin.json 同构格式新建，字段全集：
  ```json {title="NPC 定义示例（villager.json，按 goblin.json 同构）"}
  {
    "id": "villager",
    "name": "拄拐的老村民",
    "description": "他眼神浑浊，腰间挂着半个干瘪的酒囊，看起来像是从更深的林子里逃出来的。",
    "hp": 1,
    "attack": 0,
    "defeat_message": "（这是个非战斗 NPC，正常游戏流程不会触发此消息。）",
    "victory_message": "（同上。）"
  }
  ```

#### 3. items/welcome_letter.json（新建）
按 items/sword.json 同构格式新建，字段全集：
  ```json {title="物品定义示例（welcome_letter.json，按 sword.json 同构）"}
  {
    "id": "welcome_letter",
    "name": "皱巴巴的求救信",
    "description": "信纸边缘有暗红色斑点，字迹潦草：『若您看到此信……』",
    "type": "quest_item",
    "attack": 0,
    "durability": 1,
    "use_message": "你展开信纸，墨迹被汗水洇开。"
  }
  ```

### 约束条件
- 新建文件的 `id` 字段必须与文件名 stem 完全一致（否则 validators 会触发 warning）
- 不修改任何其他场景、物品或 NPC 的现有定义
- 完成后确认三个文件都已正确更新，且 `pytest tests/test_validators.py` 仍 0 失败