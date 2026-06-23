---
name: code-review
description: 标准代码评审流程：六步走，从读 diff 到给出结论。
---

## 触发条件

用户请求是"评审 PR"、"review this branch"或包含 `code review` 关键词时使用。

## 步骤

1. 用 `git diff` 读出本次改动的完整 diff
2. Grep 改动文件中被修改的函数在仓库其他位置的调用点
3. 读改动文件相邻的测试文件，判断测试覆盖是否充分
4. 检查是否引入了新依赖；如有，确认其许可证与维护状态
5. 用 TodoWrite 把发现的问题列成清单，每项标注严重度
6. 给出结论：blockers / suggestions / nits 三档分类

## 输出格式

总结部分用三档分类的列表，每条引用对应文件路径与行号。