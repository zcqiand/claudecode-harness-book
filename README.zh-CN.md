# Harness工程：围绕 Claude Code 构建可靠系统 - 代码清单

[English](README.md) | [日本語](README.ja.md) | 简体中文 | [繁體中文](README.zh-TW.md) | [Deutsch](README.de.md) | [Español](README.es.md)

## 关于本书

《Harness工程：围绕 Claude Code 构建可靠系统》是一本「应用驱动型」的 AI 工程化实战书，首次系统阐述「AI Agent = 模型（Model）+ 工程化能力（Harness）」这一工程公式，教你从「抽卡式交互」走向「可控输出」——问题不在于模型能力，而在于工程化能力。全书 20 章分四卷：控制平面卷通过对比实验与第一性原理建立 Harness 工程认知，讲透上下文治理与权限边界；执行引擎卷深入 Agent Loop 与 Query Loop，覆盖任务分解、多文件协作、错误恢复与持久化；端到端项目卷交付完整的生产级财务报销流程系统；规模化卷进入多代理架构、团队知识管理、成本控制与安全合规。

技术栈与版本：基于 Claude Code（2026 年 Q2 版本）与 Claude Sonnet 4.6 / Claude Opus 4.7 模型；实战项目横跨 Python 3.10+（文字冒险 RPG 游戏）、Java 21 + Spring Boot 3.3 + React 18 + PostgreSQL 16（财务报销系统）等技术栈，并落地 CI/CD 与多智能体协作实践。

目标读者：面向大学生就业群体与转型程序员——具备 Python 编程基础、希望掌握 AI 应用开发实战技能的开发者，以及想在团队与企业环境中规模化、低成本用好 Claude Code 的工程师。读完你将建立「Model + Harness」的认知框架，能交付数据库、API、前端、部署齐备的完整系统，并显著减少 Token 浪费、提高一次成功率。

## 本书特点

**第一，核心方法论创新。** 首次系统阐述「AI Agent = Model + Harness」工程公式，教的不是工具操作手册，而是工程化使用 AI 的完整方法论与思维框架。

**第二，残酷对比实验开局。** 用同一段 Prompt 在「裸 API 调用」与「完整 Harness」两种环境下执行，用数据直观展示结果的天壤之别，让你亲眼看到 Harness 工程的价值。

**第三，三大递进式实战案例。** 文字冒险 RPG 游戏、财务报销流程系统、AI 学习辅导多智能体系统覆盖从个人开发到团队协作的完整场景，每个案例都是完整可运行的项目。

**第四，精准控制与成本导向。** 讲解结构化输出、约束声明、上下文预加载等精准控制技巧，并把能力锁进 settings.json、权限、Hooks、headless 模式等可部署配置，收口于成本控制与 Token 经济学，预算有限的团队也能用好 AI。

## 代码清单说明

本书所有代码清单均收录于本目录，对应书稿中「代码清单 N-M」标题块。

### 运行环境

```bash
# 运行环境：需 Claude Code CLI 与 Python 3.10+（RPG 案例为纯标准库实现，无第三方依赖），先验证两者可用
claude --version
python3 --version
# 运行单个 bash 清单（以第 1 章「原生安装Claude Code」为例）
bash "src/代码清单1-3_ 原生安装Claude Code.sh"
# 运行 Python 清单：进入文字冒险 RPG 工程（text-adventure-rpg）安装后启动
cd text-adventure-rpg
pip install -e .
text-rpg
```

### 目录结构

```
src/
├── 代码清单1-* … 代码清单20-*   # 第 1-20 章，共 166 个清单文件（命名「代码清单N-M_ 描述.扩展名」）
└── extracted_code_manifest.json   # 全部清单索引（title/lang/chapter_file/line/extracted_file/source）
```
