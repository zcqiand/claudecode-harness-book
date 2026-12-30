# Harness Engineering: Building Reliable Systems Around Claude Code - Code Listings

## 📖 Buy the Book · 购买本书

This repository is the companion code for the book. All editions & purchase links: **[https://author.xiangru.uk/books/harness-engineering](https://author.xiangru.uk/books/harness-engineering)**

- 纸书（天猫）: https://detail.tmall.com/item.htm?id=1102475233548&skuId=6160687352199
- 纸书（京东）: https://item.jd.com/10239858650948.html

English | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Deutsch](README.de.md) | [Español](README.es.md)

## About This Book

*Harness Engineering: Building Reliable Systems Around Claude Code* is an application-driven, hands-on book on AI engineering. It is the first to systematically set out the engineering formula "AI Agent = Model + Harness" and teaches you how to move from "gacha-style interaction" to "controllable output" — the problem lies not in model capability but in engineering capability. Its 20 chapters are organized into four volumes: the control-plane volume builds a Harness engineering mindset through controlled experiments and first principles and explains context governance and permission boundaries in depth; the execution-engine volume goes deep into the Agent Loop and Query Loop, covering task decomposition, multi-file collaboration, error recovery, and persistence; the end-to-end project volume delivers a complete production-grade expense reimbursement workflow system; and the scale volume moves into multi-agent architecture, team knowledge management, cost control, and security compliance.

Tech stack and versions: based on Claude Code (Q2 2026 release) and the Claude Sonnet 4.6 / Claude Opus 4.7 models. The hands-on projects span Python 3.10+ (a text-adventure RPG game) and Java 21 + Spring Boot 3.3 + React 18 + PostgreSQL 16 (the expense reimbursement system), and put CI/CD and multi-agent collaboration into practice.

Target audience: university students entering the job market and programmers in transition — developers with a foundation in Python who want practical AI application development skills, and engineers who want to use Claude Code at scale and at low cost in team and enterprise settings. After reading, you will have a "Model + Harness" mental framework, be able to deliver a complete system with database, API, front end, and deployment, and significantly reduce Token waste and improve first-pass success rates.

## What Makes This Book Different

**First, an innovation in core methodology.** It is the first to systematically set out the engineering formula "AI Agent = Model + Harness"; what it teaches is not a tool operation manual but a complete methodology and thinking framework for using AI as an engineering discipline.

**Second, it opens with a brutal head-to-head experiment.** The same Prompt is executed in two environments — a "bare API call" and a "full Harness" — and the data shows the vast difference in results at a glance, so you can see the value of Harness engineering for yourself.

**Third, three progressive hands-on cases.** A text-adventure RPG game, an expense reimbursement workflow system, and an AI tutoring multi-agent system cover the full range from solo development to team collaboration, and every case is a complete, runnable project.

**Fourth, precision control and cost orientation.** It covers precision-control techniques such as structured output, constraint declarations, and context preloading, and locks these capabilities into deployable configurations such as settings.json, permissions, Hooks, and headless mode. It closes with cost control and Token economics, so even teams with limited budgets can use AI well.

## About the Code Listings

All code listings in this book are collected in this directory and correspond to the "代码清单 N-M" (Listing N-M) caption blocks in the manuscript.

### Environment

```bash
# Environment: Claude Code CLI and Python 3.10+ are required (the RPG case uses only the standard library, with no third-party dependencies); first verify that both are available
claude --version
python3 --version
# Run a single bash listing (using Chapter 1, "Native Installation of Claude Code", as an example)
bash "src/代码清单1-3_ 原生安装Claude Code.sh"
# Run a Python listing: enter the text-adventure RPG project (text-adventure-rpg), install it, then launch it
cd text-adventure-rpg
pip install -e .
text-rpg
```

### Directory Structure

```
src/
├── 代码清单1-* … 代码清单20-*   # Chapters 1-20, 152 listing files in total (named 「代码清单N-M_ 描述.扩展名」, i.e. ListingN-M_description.ext)
└── extracted_code_manifest.json   # Index of all listings (title/lang/chapter_file/line/extracted_file/source)
```
