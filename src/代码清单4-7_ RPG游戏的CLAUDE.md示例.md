# 文字冒险RPG游戏

一个用 Python 开发的文字冒险 RPG 游戏，支持多场景探索、物品系统和简单战斗。
完整可运行项目：`code/text-adventure-rpg/`。

## 技术栈

- 语言：Python 3.10+
- 包管理：pyproject.toml（hatchling 构建）
- 数据存储：包内 JSON 文件（`src/text_adventure_rpg/data/`）
- 代码组织：src layout，业务模块化

## 项目结构

~~~
src/text_adventure_rpg/
├── __main__.py        # Agent Loop 入口（第 6 章）
├── engine.py          # 控制平面四环节：perceive/plan/act/verify（第 3 章）
├── scenes.py          # 场景加载（按引用维度分文件，第 8 章）
├── items.py           # 物品系统
├── npcs.py            # NPC 模板 + 运行期可变状态
├── persistence.py     # 存档读档（第 10 章，原子写入）
└── data/              # 场景/物品/NPC 定义 JSON
    ├── scenes/forest.json
    ├── items/sword.json
    └── npcs/goblin.json
~~~

## 编码规范

- 零伪代码：禁止 `...` 占位、`pass` 占位、`TODO` 占位
- 数据驱动：场景/物品/NPC 必须从 `data/` 加载，禁止硬编码到 Python 文件
- 所有状态变更必须通过 `Engine` 实例，禁止外部模块直接写入 `GameState`
- 场景与物品/NPC 模板用 `@dataclass(frozen=True)`，运行期可变状态单独建类
- 战斗伤害计算：玩家有武器时取武器 attack，否则徒手伤害 2

## 游戏规则

### 场景切换
- 玩家输入方向词（如 `north`）等同 `go <方向>`
- 切换场景前必须先击败当前场景的所有 NPC
- 玩家状态（HP、背包）全局保持

### 物品系统
- 拾取物品：`take <id>`（场景物品列表移除，背包追加）
- 物品定义为 `frozen` dataclass，禁止运行期改基础数据

### 战斗系统
- 进入有 NPC 的场景显式触发 `attack <id>`
- 回合制：玩家先攻，NPC 反击
- 玩家 HP 归零则游戏结束（`Engine.verify()` 在事件后宣布）