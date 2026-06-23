#!/usr/bin/env python3
"""
财务报销系统项目初始化脚本
基于Claude Code完成项目脚手架创建
"""

import os
from pathlib import Path


class ExpenseSystemInitializer:
    """财务报销系统初始化器"""
    
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.project_name = "expense-system"
    
    def create_directory_structure(self):
        """创建项目目录结构"""
        dirs = [
            # 后端目录
            "backend/src/main/java/com/expense/{api,service,repository,model,dto,config}",
            "backend/src/main/resources/{mapper,mapper,xml}",
            "backend/src/test/java/com/expense",
            # 前端目录
            "frontend/src/{views,components,router,store,api,assets}",
            "frontend/public",
            # 文档目录
            "docs/{requirements,design,api,test}",
            # 部署目录
            "deploy/{docker,k8s,scripts}",
            # 上下文目录
            "context"
        ]
        
        for d in dirs:
            path = self.project_path / d
            path.mkdir(parents=True, exist_ok=True)
            print(f"创建目录: {path}")
    
    def create_claude_md(self):
        """创建CLAUDE.md主上下文文件"""
        claude_md_content = """# 财务报销系统

## 项目概述
企业内部财务报销系统，支持报销单创建、多级审批、财务审核、付款记录等功能。

## 技术栈
- 后端：Spring Boot 3.x + MyBatis-Plus
- 前端：React 18 + Ant Design 5.x
- 数据库：MySQL 8.0
- 缓存：Redis 7.x
- 消息队列：RabbitMQ

## 核心业务流程
报销单创建 → 提交 → 审批 → 财务审核 → 付款 → 归档

## 权限模型
- 报销申请人：创建、修改自己的报销单
- 直接主管：审批≤1000元报销单
- 部门经理：审批1001-5000元报销单
- 总监：审批＞5000元报销单
- 财务：财务审核、发起付款

## 上下文治理
- 模块级上下文隔离
- 跨模块操作需同时加载相关上下文
- 敏感操作需要二次确认

## 禁止事项
- 禁止直接修改生产环境配置
- 禁止删除用户数据
- 禁止绕过审批流程
"""
        
        claude_path = self.project_path / "CLAUDE.md"
        with open(claude_path, "w", encoding="utf-8") as f:
            f.write(claude_md_content)
        print(f"创建文件: {claude_path}")
    
    def create_module_contexts(self):
        """创建模块级上下文文件"""
        modules = {
            "expense": {
                "name": "报销单模块",
                "description": "报销单的创建、修改、提交、查询等功能"
            },
            "approval": {
                "name": "审批流程模块", 
                "description": "多级审批、审批规则、驳回转交等功能"
            },
            "finance": {
                "name": "财务处理模块",
                "description": "财务审核、付款操作、发票管理等功能"
            },
            "report": {
                "name": "报表统计模块",
                "description": "部门报表、个人报表、预算统计等功能"
            }
        }
        
        for module_id, module_info in modules.items():
            context_content = f"""# {module_info['name']}上下文

## 模块概述
{module_info['description']}

## 核心实体
- 报销单（Expense）：id, applicant_id, amount, type, status, created_at
- 报销明细（ExpenseItem）：id, expense_id, description, amount, receipt_url

## 核心API
- POST /api/v1/expense - 创建报销单
- GET /api/v1/expense/{{id}} - 获取报销单详情
- PUT /api/v1/expense/{{id}} - 更新报销单
- POST /api/v1/expense/{{id}}/submit - 提交报销单

## 业务规则
- 报销单状态：草稿(DRAFT) → 已提交(SUBMITTED) → 审批中(APPROVING) → 审批通过(APPROVED) → 财务审核中(FINANCE_REVIEWING) → 待付款(PAID_PENDING) → 已付款(PAID) → 已归档(ARCHIVED)
- 驳回报销单状态：APPROVING → 驳回(REJECTED) → 返回申请人修改

## 注意事项
- 报销单提交后不能直接修改，需先驳回
- 删除只允许操作草稿状态的报销单
"""
            
            context_path = self.project_path / "context" / f"{module_id}-context.md"
            with open(context_path, "w", encoding="utf-8") as f:
                f.write(context_content)
            print(f"创建文件: {context_path}")
    
    def create_readme(self):
        """创建README文件"""
        readme_content = """# 财务报销系统

## 项目简介
企业内部财务报销系统，支持报销单创建、多级审批、财务审核、付款记录等功能。

## 快速启动

### 前置要求
- JDK 17+
- Node.js 18+
- MySQL 8.0+
- Redis 7.x+

### 后端启动