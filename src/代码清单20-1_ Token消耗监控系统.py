from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
import json
import time

class CostAlertLevel(Enum):
    NONE = "none"
    WARNING = "warning"     # 达到预算的80%
    CRITICAL = "critical"   # 达到预算的95%
    EXCEEDED = "exceeded"   # 超过预算

@dataclass
class TokenUsage:
    """单次Token使用记录"""
    timestamp: float
    input_tokens: int
    output_tokens: int
    model: str
    cost: float  # 美元
    task_id: Optional[str] = None
    session_id: Optional[str] = None

@dataclass
class CostBudget:
    """成本预算配置"""
    daily_limit: float = 50.0      # 每日预算（美元）
    per_call_limit: float = 0.5    # 单次调用上限（美元）
    alert_thresholds: Dict[CostAlertLevel, float] = field(
        default_factory=lambda: {
            CostAlertLevel.WARNING: 0.8,
            CostAlertLevel.CRITICAL: 0.95,
            CostAlertLevel.EXCEEDED: 1.0
        }
    )

class CostMonitor:
    """成本监控器"""
    
    # Claude API pricing (示例价格，实际请查阅官方定价)
    PRICING = {
        "claude-opus-4-5": {"input": 0.000003, "output": 0.000015},  # per token
        "claude-sonnet-4-5": {"input": 0.000001, "output": 0.000005},
        "claude-haiku-4-5": {"input": 0.0000001, "output": 0.0000005}
    }
    
    def __init__(self, budget: Optional[CostBudget] = None):
        self.budget = budget or CostBudget()
        self.usage_records: List[TokenUsage] = []
        self.daily_costs: Dict[str, float] = {}
        self.alert_callbacks: List[callable] = []
    
    def record_usage(
        self,
        input_tokens: int,
        output_tokens: int,
        model: str,
        task_id: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> TokenUsage:
        """记录一次Token使用"""
        pricing = self.PRICING.get(model, self.PRICING["claude-sonnet-4-5"])
        input_cost = input_tokens * pricing["input"]
        output_cost = output_tokens * pricing["output"]
        total_cost = input_cost + output_cost
        
        usage = TokenUsage(
            timestamp=time.time(),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            model=model,
            cost=total_cost,
            task_id=task_id,
            session_id=session_id
        )
        
        self.usage_records.append(usage)
        self._update_daily_cost(usage)
        self._check_alerts(usage)
        
        return usage
    
    def _update_daily_cost(self, usage: TokenUsage):
        """更新每日成本统计"""
        date_key = datetime.fromtimestamp(usage.timestamp).strftime("%Y-%m-%d")
        self.daily_costs[date_key] = self.daily_costs.get(date_key, 0.0) + usage.cost
    
    def _check_alerts(self, usage: TokenUsage):
        """检查是否触发告警"""
        date_key = datetime.fromtimestamp(usage.timestamp).strftime("%Y-%m-%d")
        today_cost = self.daily_costs.get(date_key, 0.0)
        daily_limit = self.budget.daily_limit
        
        for level, threshold in sorted(
            self.budget.alert_thresholds.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            if today_cost >= daily_limit * threshold:
                self._trigger_alert(level, today_cost, usage)
                break
    
    def _trigger_alert(self, level: CostAlertLevel, current_cost: float, usage: TokenUsage):
        """触发告警"""
        for callback in self.alert_callbacks:
            callback(level, current_cost, usage)
    
    def on_alert(self, callback: callable):
        """注册告警回调"""
        self.alert_callbacks.append(callback)
    
    def get_cost_summary(
        self,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        task_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取成本汇总"""
        filtered = self.usage_records
        
        if start_time:
            filtered = [u for u in filtered if u.timestamp >= start_time]
        if end_time:
            filtered = [u for u in filtered if u.timestamp <= end_time]
        if task_id:
            filtered = [u for u in filtered if u.task_id == task_id]
        
        if not filtered:
            return {"total_cost": 0, "count": 0, "avg_cost": 0}
        
        total_cost = sum(u.cost for u in filtered)
        total_input = sum(u.input_tokens for u in filtered)
        total_output = sum(u.output_tokens for u in filtered)
        
        return {
            "total_cost": total_cost,
            "count": len(filtered),
            "avg_cost": total_cost / len(filtered),
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "max_single_cost": max(u.cost for u in filtered),
            "min_single_cost": min(u.cost for u in filtered)
        }
    
    def get_daily_breakdown(self, days: int = 7) -> Dict[str, float]:
        """获取每日成本明细"""
        cutoff = time.time() - (days * 24 * 3600)
        recent_records = [u for u in self.usage_records if u.timestamp >= cutoff]
        
        daily = {}
        for record in recent_records:
            date_key = datetime.fromtimestamp(record.timestamp).strftime("%Y-%m-%d")
            daily[date_key] = daily.get(date_key, 0.0) + record.cost
        
        return daily
    
    def export_usage_log(self, filepath: str):
        """导出会话日志"""
        with open(filepath, 'w', encoding='utf-8') as f:
            for usage in self.usage_records:
                f.write(json.dumps({
                    "timestamp": datetime.fromtimestamp(usage.timestamp).isoformat(),
                    "input_tokens": usage.input_tokens,
                    "output_tokens": usage.output_tokens,
                    "model": usage.model,
                    "cost": usage.cost,
                    "task_id": usage.task_id,
                    "session_id": usage.session_id
                }, ensure_ascii=False) + '\n')

# 使用示例
monitor = CostMonitor()

# 注册告警回调
def cost_alert_handler(level: CostAlertLevel, current_cost: float, usage: TokenUsage):
    print(f"[告警] 级别: {level.value}, 当前成本: ${current_cost:.4f}, 调用时间: {datetime.fromtimestamp(usage.timestamp).isoformat()}")

monitor.on_alert(cost_alert_handler)

# 模拟记录几次API调用
records = [
    (8000, 500, "claude-sonnet-4-5"),
    (12000, 1200, "claude-sonnet-4-5"),
    (5000, 2000, "claude-sonnet-4-5"),
]

for task_id, (input_t, output_t, model) in enumerate(records):
    usage = monitor.record_usage(input_t, output_t, model, task_id=f"task-{task_id}")
    print(f"记录 #{task_id}: 费用 ${usage.cost:.6f}")

# 获取成本汇总
summary = monitor.get_cost_summary()
print(f"\n成本汇总:")
print(f"  总费用: ${summary['total_cost']:.4f}")
print(f"  调用次数: {summary['count']}")
print(f"  平均费用: ${summary['avg_cost']:.6f}")
print(f"  输入Token: {summary['total_input_tokens']:,}")
print(f"  输出Token: {summary['total_output_tokens']:,}")

# 获取每日明细
daily = monitor.get_daily_breakdown()
print(f"\n每日成本:")
for date, cost in sorted(daily.items()):
    print(f"  {date}: ${cost:.4f}")