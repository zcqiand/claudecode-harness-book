# 项目背景

这是一个文字冒险 RPG 游戏，使用 Python 3.10+ 开发。
完整可运行项目：`code/text-adventure-rpg/`。

## 技术栈

- 语言：Python 3.10+
- 包管理：pyproject.toml（hatchling 构建）
- 数据存储：包内 JSON 文件（importlib.resources 读取）
- 测试：pytest

## 编码规范

- 零伪代码：禁止 `...` 占位、`pass` 占位、`TODO` 注释
- 数据驱动：场景/物品/NPC 必须从 `data/` 加载，禁止硬编码到 Python 文件
- 所有状态变更必须通过 `Engine` 实例，禁止外部模块直接写入 `GameState`
- 战斗伤害公式：玩家有武器时取武器 attack，否则徒手伤害 2