# Harness工程：圍繞 Claude Code 構建可靠系統 - 程式碼清單

[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | 繁體中文 | [Deutsch](README.de.md) | [Español](README.es.md)

## 關於本書

《Harness工程：圍繞 Claude Code 構建可靠系統》是一本「應用驅動型」的 AI 工程化實戰書，首次系統闡述「AI Agent = 模型（Model）+ 工程化能力（Harness）」這一工程公式，教你從「抽卡式互動」走向「可控輸出」——問題不在於模型能力，而在於工程化能力。全書 20 章分四卷：控制平面卷透過對比實驗與第一性原理建立 Harness 工程認知，講透上下文治理與許可權邊界；執行引擎卷深入 Agent Loop 與 Query Loop，覆蓋任務分解、多檔案協作、錯誤恢復與持久化；端到端專案卷交付完整的生產級財務報銷流程系統；規模化捲進入多代理架構、團隊知識管理、成本控制與安全合規。

技術棧與版本：基於 Claude Code（2026 年 Q2 版本）與 Claude Sonnet 4.6 / Claude Opus 4.7 模型；實戰專案橫跨 Python 3.10+（文字冒險 RPG 遊戲）、Java 21 + Spring Boot 3.3 + React 18 + PostgreSQL 16（財務報銷系統）等技術棧，並落地 CI/CD 與多智慧體協作實踐。

目標讀者：面向大學生就業群體與轉型程式設計師——具備 Python 程式設計基礎、希望掌握 AI 應用開發實戰技能的開發者，以及想在團隊與企業環境中規模化、低成本用好 Claude Code 的工程師。讀完你將建立「Model + Harness」的認知框架，能交付資料庫、API、前端、部署齊備的完整系統，並顯著減少 Token 浪費、提高一次成功率。

## 本書特點

**第一，核心方法論創新。** 首次系統闡述「AI Agent = Model + Harness」工程公式，教的不是工具操作手冊，而是工程化使用 AI 的完整方法論與思維框架。

**第二，殘酷對比實驗開局。** 用同一段 Prompt 在「裸 API 呼叫」與「完整 Harness」兩種環境下執行，用資料直觀展示結果的天壤之別，讓你親眼看到 Harness 工程的價值。

**第三，三大遞進式實戰案例。** 文字冒險 RPG 遊戲、財務報銷流程系統、AI 學習輔導多智慧體系統覆蓋從個人開發到團隊協作的完整場景，每個案例都是完整可執行的專案。

**第四，精準控制與成本導向。** 講解結構化輸出、約束宣告、上下文預載入等精準控制技巧，並把能力鎖進 settings.json、許可權、Hooks、headless 模式等可部署設定，收口於成本控制與 Token 經濟學，預算有限的團隊也能用好 AI。

## 程式碼清單說明

本書所有程式碼清單均收錄於本目錄，對應書稿中「程式碼清單 N-M」標題塊。

### 執行環境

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

### 目錄結構

```
src/
├── 代码清单1-* … 代码清单20-*   # 第 1-20 章，共 166 个清单文件（命名「代码清单N-M_ 描述.扩展名」）
└── extracted_code_manifest.json   # 全部清单索引（title/lang/chapter_file/line/extracted_file/source）
```
