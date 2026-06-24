# RPG文字冒险游戏

这是一个使用 Python 开发的文字冒险 RPG 游戏。完整可运行项目仓库：
`code/text-adventure-rpg/`。

## 项目目标

创建一个可以玩的文字冒险游戏，包含以下核心功能：

- 角色创建与属性管理
- 多场景探索
- 物品系统
- 简单战斗系统

## 技术栈

- 语言：Python 3.10+
- 包管理：pyproject.toml（hatchling 构建）
- 数据存储：包内 JSON 文件（importlib.resources 读取）

## 开发约定

- 所有源代码放在 `src/text_adventure_rpg/` 包内（src layout）
- 场景/物品/NPC 数据放在 `src/text_adventure_rpg/data/` 子目录
- 控制台 I/O 集中在 `__main__.py`，业务模块禁止直接 `print`
- 入口：`text-rpg` 命令（由 console_scripts 注册）