# 项目名 — 团队知识入口

## 构建与测试
- 构建：`pnpm build`
- 测试：`pnpm test`（单元）/ `pnpm test:e2e`（端到端）
- Lint：`pnpm lint`，commit 前必跑

## 目录约定
- `src/api/**` — HTTP 入口层，禁止直接调 DB
- `src/domain/**` — 领域模型，无副作用
- `src/infra/**` — 外部集成（DB、第三方）

## 强约束
- 修改 `src/api/**` 时必须同步更新 `tests/api/**`
- 提交前必须跑通 `pnpm lint && pnpm test`
- 新增依赖前先在 PR 描述里说明替代方案为何不可用

## 路径限定规则
本项目按模块拆了细则到 `.claude/rules/`，编辑对应路径下文件时会自动触发。

## 兼容老工具链
@AGENTS.md