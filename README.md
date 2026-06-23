# claudecode-harness-book

《Harness 工程：围绕 Claude Code 构建可靠系统》一书的**章节代码片段索引仓库**。

## 仓库定位

本仓库由 [extract_code.py](../../.claude/scripts/extract_code.py) 从书稿章节自动提取生成，按章节文件名打散到 `src/` 下，便于查阅与对照。

**它不是一个可运行项目**，仅作为代码片段的"索引镜像"。书中三个完整可部署的案例项目，各自独立仓库：

| 案例 | 仓库 | 覆盖章节 | 技术栈 |
|------|------|---------|--------|
| 文字冒险 RPG | [text-adventure-rpg](https://github.com/zcqiand/text-adventure-rpg) | 第 1-10 章（卷一卷二） | Python 3.10+ |
| 财务报销系统 | [expense-reimbursement](https://github.com/zcqiand/expense-reimbursement) | 第 11-16 章（卷三） | Spring Boot 3.x + PostgreSQL 16 + React 18 |
| AI 学习辅导多智能体 | [ai-tutoring-multi-agent](https://github.com/zcqiand/ai-tutoring-multi-agent) | 第 17-20 章（卷四） | Claude Agent SDK + Python |

## 目录结构

```
claudecode-harness-book/
├── README.md          ← 本文件
├── .gitignore
├── LICENSE            ← MIT
└── src/               ← extract_code.py 自动产物，按章节文件名命名
    ├── 代码清单1-1_CLAUDE.md示例.md
    ├── chapter011_code14.sh
    └── ...
```

## 重新生成 src/

```bash
python .claude/scripts/extract_code.py output/xr-know-005
```

## 配套书籍

- **书名**：Harness 工程：围绕 Claude Code 构建可靠系统
- **作者**：南荣相如
- **GitHub**：https://github.com/zcqiand/claudecode-harness-book
- **Issues**：https://github.com/zcqiand/claudecode-harness-book/issues
