# 项目背景

这是一个财务报销系统，使用TypeScript开发。

## 技术栈

- 后端：Node.js + Express
- 数据库：PostgreSQL
- ORM：Prisma

## 编码规范

- 使用async/await处理异步
- 所有API返回值统一为 `{success, data, error}` 格式
- 禁止使用 `any` 类型