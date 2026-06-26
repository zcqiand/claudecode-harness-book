# Harness工程：围绕 Claude Code 构建可靠系统 - 代码清单

> **本书配套代码示例库** — 从章节中提取的完整可运行代码片段索引

## 关于本书

2025年，AI辅助编程工具经历了从"代码补全"到"代理式编码（Agentic Coding）"的范式跃迁。Claude Code 作为 Anthropic 推出的旗舰级代理式编码工具，具备了读取整个代码库、直接编辑文件、运行命令、调用外部开发工具的完整能力。它不再是"帮你续写一行代码"，而是"替你交付整个任务"。

与此同时，**Harness Engineering（治理工程）** 作为一门围绕不可靠AI组件构建可靠系统的工程纪律正在快速成型。核心前提朴素而有力：模型是不可靠的，但系统可以是可靠的。Claude Code 的权限、沙箱、Hook、上下文治理、记忆系统、子代理等机制，本质上都是 Harness 的具体实现。这一视角将"使用AI工具"提升为"设计AI系统"。

本书正是在这一背景下诞生——填补市场上"系统性教授代理式编码工具"的空白，同时引入 Harness Engineering 视角，帮助读者不仅掌握 Claude Code 的操作能力，更理解其背后的工程设计哲学。

## 本书特点

**第一，应用目标驱动。** 每一章开头都明确说明「学完这章你能交付什么」，并且这些目标都是真实的可交付成果——不是「了解配置体系」，而是「能用多层配置管理不同项目的规则」。

**第二，两个完整生产级项目。** 卷三和卷四分别实现了财务报销流程系统和 AI 学习辅导多智能体两个端到端项目，覆盖需求分析、数据建模、核心业务、集成测试、部署上线全流程。

**第三，Harness Engineering 视角贯穿全书。** 权限系统是控制平面、上下文是预算、记忆是治理基础设施、Hook是确定性强制执行、子代理是不确定性分区——通过大量对比表格和决策框架帮你建立选择直觉。

## 谁应该读这本书

如果你是一名有一年及以上编程经验的开发者，熟悉 Python、JavaScript、Go、Java 等任意一门主流语言，希望将 AI 编程能力融入日常工作，这本书适合你。你可能是：

- 在互联网公司工作的后端/前端/全栈工程师，希望用 AI 减少重复编码工作
- 独立开发者或小团队成员，需要一个人完成从需求到部署的全流程
- 对 AI 编程感兴趣的技术爱好者，想了解「代理式编码」的本质边界

## 代码清单说明

本目录包含从书籍章节中提取的 169 个代码片段文件，涵盖 Harness 工程全部核心知识点。

### 📊 代码统计

- **总块数**: 169 个
- **涉及章节**: 第 1-20 章（卷一至卷四）

### 📋 按编程语言分类

| 语言 | 块数 | 说明 |
|------|------|------|
| JSON | 47 | 配置文件、API Schema、settings |
| Markdown | 29 | 文档模板、CLAUDE.md 示例 |
| Java | 22 | 财务报销系统后端（Spring Boot）|
| Bash | 17 | CLI 命令、配置脚本、Docker |
| Python | 13 | RPG 游戏、AI 辅导多智能体 |
| TSX | 9 | React 组件 |
| YAML | 7 | GitHub Actions、配置文件 |
| SQL | 5 | Flyway 迁移脚本 |
| CSS | 4 | 前端样式 |
| TypeScript | 1 | 类型定义 |

### 📂 章节覆盖

- **第 1-10 章**: 起步与核心概念（安装、配置、权限、沙箱、记忆、Agent Loop）
- **第 11-16 章**: 案例一：财务报销流程系统
- **第 17-20 章**: 案例二：AI 学习辅导多智能体系统

### 🗂️ 配套案例仓库

本书两个配套案例均为**独立可运行**的完整项目，代码即书正文对应的真实实现：

| 案例 | 技术栈 | 仓库地址 |
|------|--------|---------|
| 文字冒险 RPG 游戏 | Python 3.10+ / 状态机 / 数据驱动战斗 / 动态叙事 | [zcqiand/text-adventure-rpg](https://github.com/zcqiand/text-adventure-rpg) |
| 财务报销流程系统 | Java 21 / Spring Boot 3.3 / PostgreSQL 16 / React 18 / Docker Compose | [zcqiand/expense-reimbursement](https://github.com/zcqiand/expense-reimbursement) |
| AI 学习辅导多智能体 | Python / Claude Agent SDK | [zcqiand/ai-tutoring-multi-agent](https://github.com/zcqiand/ai-tutoring-multi-agent) |

## 如何使用代码

### 环境准备

- **Node.js**: 20+（运行 Claude Code）
- **Python**: 3.10+（运行 Python 示例）
- **Java**: 21 LTS（运行 Spring Boot 示例）
- **Claude Code**: 最新版

### 运行示例

**Bash 脚本**:

```bash
bash "代码清单1-3_ 原生安装Claude Code.sh"
```

**Python 代码**:

```bash
cd src
python "代码清单9-1_ Agent Loop 最小示例.py"
```

**Java 代码**:

```bash
cd src
# 财务报销系统后端需参考 expense-reimbursement 仓库完整运行
```

### 代码说明

每个代码文件都包含从对应章节提取的代码片段，文件名格式为 `代码清单{章号}-{描述}.{扩展名}`。

## 重新生成 src/

```bash
python .claude/scripts/extract_code.py output/xr-know-005
```

## 配套资源

- **读者交流**: 1282301776@qq.com

## ⚠️ 注意事项

1. **代码版本**: 代码基于 2026 年 Q2 的 Claude Code 版本编写，API 可能有更新
2. **依赖安装**: Java/Python 示例需参照各案例仓库的 README 安装依赖
3. **安全审查**: 生产环境使用前请审查代码，特别是涉及认证和权限的部分
4. **环境差异**: 部分代码可能需要根据实际环境调整

---

**最后更新**: 2026年6月27日
**书籍版本**: 1.0
**代码来源**: [../chapters](../chapters/)
