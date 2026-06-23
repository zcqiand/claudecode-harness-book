from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import time

class ModelTier(Enum):
    HIGH = "high"      # Claude Opus - 复杂推理
    MEDIUM = "medium"  # Claude Sonnet - 标准任务
    LOW = "low"        # Claude Haiku - 简单执行

@dataclass
class AgentCostProfile:
    """代理成本配置"""
    model_tier: ModelTier
    avg_input_tokens: int
    avg_output_tokens: int
    calls_per_task: float  # 平均每个任务需要调用几次

class MultiAgentCostOptimizer:
    """多代理成本优化器"""
    
    # 模型价格对比（相对比率）
    MODEL_RATIOS = {
        ModelTier.HIGH: 15.0,    # 基准
        ModelTier.MEDIUM: 3.0,  # 1/5价格
        ModelTier.LOW: 0.5       # 1/30价格
    }
    
    def __init__(self):
        self.agent_profiles: Dict[str, AgentCostProfile] = {}
        self.task_assignments: Dict[str, str] = {}  # 任务ID -> 代理ID
        self.execution_log: List[Dict[str, Any]] = []
    
    def register_agent(
        self,
        agent_id: str,
        model_tier: ModelTier,
        avg_input: int,
        avg_output: int,
        calls_per_task: float
    ):
        """注册代理配置"""
        self.agent_profiles[agent_id] = AgentCostProfile(
            model_tier=model_tier,
            avg_input_tokens=avg_input,
            avg_output_tokens=avg_output,
            calls_per_task=calls_per_task
        )
    
    def estimate_task_cost(
        self,
        task_type: str,
        agent_assignments: Dict[str, str]
    ) -> Dict[str, Any]:
        """估算任务成本"""
        total_cost = 0.0
        agent_costs = {}
        
        for agent_id in agent_assignments.values():
            if agent_id not in self.agent_profiles:
                continue
            
            profile = self.agent_profiles[agent_id]
            model_ratio = self.MODEL_RATIOS[profile.model_tier]
            
            # 基础成本（以MEDIUM为1）
            base_cost = (profile.avg_input_tokens + profile.avg_output_tokens) * 0.000003 * model_ratio
            task_cost = base_cost * profile.calls_per_task
            
            agent_costs[agent_id] = task_cost
            total_cost += task_cost
        
        return {
            "task_type": task_type,
            "total_estimated_cost": total_cost,
            "agent_costs": agent_costs,
            "optimization_potential": self._calculate_optimization_potential(agent_costs)
        }
    
    def _calculate_optimization_potential(self, agent_costs: Dict[str, float]) -> Dict[str, Any]:
        """计算优化潜力"""
        total = sum(agent_costs.values())
        
        # 找出可以降级的代理
        downgrade_candidates = []
        for agent_id, profile in self.agent_profiles.items():
            if profile.model_tier == ModelTier.HIGH:
                current_cost = agent_costs.get(agent_id, 0)
                downgrade_cost = current_cost / 5  # 降级到MEDIUM
                downgrade_candidates.append({
                    "agent_id": agent_id,
                    "current_cost": current_cost,
                    "downgrade_cost": downgrade_cost,
                    "savings": current_cost - downgrade_cost
                })
        
        total_savings = sum(c["savings"] for c in downgrade_candidates)
        
        return {
            "downgrade_candidates": downgrade_candidates,
            "potential_savings": total_savings,
            "savings_percentage": (total_savings / total * 100) if total > 0 else 0
        }
    
    def optimize_assignments(
        self,
        tasks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """优化任务分配"""
        total_original_cost = 0.0
        total_optimized_cost = 0.0
        
        optimized_assignments = []
        
        for task in tasks:
            task_type = task.get("type", "default")
            original_agents = task.get("agents", [])
            
            # 估算原始成本
            original_estimate = self.estimate_task_cost(task_type, 
                {f"agent_{i}": a for i, a in enumerate(original_agents)})
            total_original_cost += original_estimate["total_estimated_cost"]
            
            # 优化分配（示例：简单策略-将HIGH降级为MEDIUM）
            optimized_agents = []
            for agent_id in original_agents:
                profile = self.agent_profiles.get(agent_id)
                if profile and profile.model_tier == ModelTier.HIGH:
                    # 创建一个降级后的配置
                    low_agent_id = f"{agent_id}_low"
                    self.agent_profiles[low_agent_id] = AgentCostProfile(
                        model_tier=ModelTier.LOW,
                        avg_input_tokens=profile.avg_input_tokens,
                        avg_output_tokens=profile.avg_output_tokens,
                        calls_per_task=profile.calls_per_task
                    )
                    optimized_agents.append(low_agent_id)
                else:
                    optimized_agents.append(agent_id)
            
            # 估算优化后成本
            optimized_estimate = self.estimate_task_cost(task_type,
                {f"agent_{i}": a for i, a in enumerate(optimized_agents)})
            total_optimized_cost += optimized_estimate["total_estimated_cost"]
            
            optimized_assignments.append({
                "task_id": task.get("id"),
                "original_agents": original_agents,
                "optimized_agents": optimized_agents,
                "original_cost": original_estimate["total_estimated_cost"],
                "optimized_cost": optimized_estimate["total_estimated_cost"]
            })
        
        return {
            "total_original_cost": total_original_cost,
            "total_optimized_cost": total_optimized_cost,
            "total_savings": total_original_cost - total_optimized_cost,
            "savings_percentage": ((total_original_cost - total_optimized_cost) / total_original_cost * 100) 
                                  if total_original_cost > 0 else 0,
            "task_assignments": optimized_assignments
        }

# 使用示例
optimizer = MultiAgentCostOptimizer()

# 注册多代理配置
optimizer.register_agent("planner", ModelTier.HIGH, 8000, 2000, 1.0)
optimizer.register_agent("executor", ModelTier.MEDIUM, 5000, 1500, 2.0)
optimizer.register_agent("reviewer", ModelTier.LOW, 3000, 1000, 1.5)

# 定义任务
tasks = [
    {"id": "task-001", "type": "code_generation", "agents": ["planner", "executor"]},
    {"id": "task-002", "type": "code_review", "agents": ["reviewer"]},
    {"id": "task-003", "type": "complex_reasoning", "agents": ["planner", "executor", "reviewer"]},
]

# 优化分配
result = optimizer.optimize_assignments(tasks)

print("=== 多代理成本优化分析 ===")
print(f"原始总成本: ${result['total_original_cost']:.4f}")
print(f"优化后总成本: ${result['total_optimized_cost']:.4f}")
print(f"节省成本: ${result['total_savings']:.4f} ({result['savings_percentage']:.1f}%)")

print("\n=== 任务分配详情 ===")
for task_result in result["task_assignments"]:
    print(f"\n任务 {task_result['task_id']}:")
    print(f"  原始成本: ${task_result['original_cost']:.4f}")
    print(f"  优化后成本: ${task_result['optimized_cost']:.4f}")
    print(f"  原始代理: {task_result['original_agents']}")
    print(f"  优化代理: {task_result['optimized_agents']}")