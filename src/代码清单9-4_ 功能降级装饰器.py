import time
import random
from functools import wraps
from typing import Callable, Any, Optional, Dict, List, Type
from dataclasses import dataclass
from enum import Enum

class ServiceStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    FAILED = "failed"

@dataclass
class DegradationConfig:
    """降级配置"""
    service_name: str
    fallback_func: Optional[Callable] = None
    fallback_value: Any = None
    health_check_interval: int = 60  # 健康检查间隔（秒）
    degradation_threshold: int = 3    # 连续失败次数阈值

class ServiceHealthMonitor:
    """服务健康状态监控"""
    
    def __init__(self):
        self.services: Dict[str, ServiceStatus] = {}
        self.failure_counts: Dict[str, int] = {}
        self.last_success: Dict[str, float] = {}
        self.fallbacks: Dict[str, Callable] = {}
    
    def register_service(self, name: str, fallback: Optional[Callable] = None):
        """注册服务"""
        self.services[name] = ServiceStatus.HEALTHY
        self.failure_counts[name] = 0
        self.fallbacks[name] = fallback
    
    def record_success(self, name: str):
        """记录成功调用"""
        self.services[name] = ServiceStatus.HEALTHY
        self.failure_counts[name] = 0
        self.last_success[name] = time.time()
    
    def record_failure(self, name: str) -> ServiceStatus:
        """记录失败调用"""
        self.failure_counts[name] = self.failure_counts.get(name, 0) + 1
        
        if self.failure_counts[name] >= 3:
            self.services[name] = ServiceStatus.DEGRADED
        if self.failure_counts[name] >= 5:
            self.services[name] = ServiceStatus.FAILED
        
        return self.services[name]
    
    def get_status(self, name: str) -> ServiceStatus:
        """获取服务状态"""
        return self.services.get(name, ServiceStatus.FAILED)
    
    def get_fallback(self, name: str) -> Optional[Callable]:
        """获取降级函数"""
        return self.fallbacks.get(name)


# 全局健康监控器
health_monitor = ServiceHealthMonitor()

def degrade_on_failure(
    fallback_func: Optional[Callable] = None,
    fallback_value: Any = None,
    service_name: Optional[str] = None
):
    """
    降级装饰器
    
    当服务失败时，尝试使用降级方案。
    如果降级方案也失败，则返回fallback_value。
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            name = service_name or func.__name__
            
            # 注册服务（如果未注册）
            if name not in health_monitor.services:
                health_monitor.register_service(name, fallback_func)
            
            try:
                result = func(*args, **kwargs)
                health_monitor.record_success(name)
                return result
                
            except Exception as e:
                status = health_monitor.record_failure(name)
                print(f"Service '{name}' failed: {e}. Status: {status.value}")
                
                # 尝试降级方案
                fallback = health_monitor.get_fallback(name)
                if fallback:
                    print(f"Attempting fallback for '{name}'...")
                    try:
                        if callable(fallback):
                            return fallback(*args, **kwargs)
                        return fallback
                    except Exception as fallback_error:
                        print(f"Fallback also failed: {fallback_error}")
                
                # 返回默认值
                if fallback_value is not None:
                    return fallback_value
                
                # 重新抛出异常
                raise
        
        return wrapper
    return decorator

class GracefulDegradationManager:
    """优雅降级管理器"""
    
    def __init__(self):
        self.feature_states: Dict[str, ServiceStatus] = {}
        self.feature_configs: Dict[str, Dict] = {}
    
    def register_feature(self, name: str, levels: List[str] = None):
        """
        注册功能及其降级级别
        
        Args:
            name: 功能名称
            levels: 降级级别列表，例如 ["full", "basic", "minimal", "disabled"]
        """
        self.feature_states[name] = ServiceStatus.HEALTHY
        self.feature_configs[name] = {
            "levels": levels or ["full"],
            "current_level": levels[0] if levels else "full" if 0 else "disabled"
        }
    
    def set_level(self, name: str, level: str):
        """设置功能的当前降级级别"""
        if name in self.feature_configs:
            levels = self.feature_configs[name]["levels"]
            if level in levels:
                self.feature_configs[name]["current_level"] = level
                print(f"Feature '{name}' set to level: {level}")
    
    def get_level(self, name: str) -> str:
        """获取功能的当前降级级别"""
        if name in self.feature_configs:
            return self.feature_configs[name]["current_level"]
        return "disabled"
    
    def should_execute(self, name: str, required_level: str = "full") -> bool:
        """检查功能是否应该在指定级别执行"""
        if name not in self.feature_configs:
            return False
        
        levels = self.feature_configs[name]["levels"]
        current_idx = levels.index(self.feature_configs[name]["current_level"])
        required_idx = levels.index(required_level) if required_level in levels else len(levels)
        
        return current_idx <= required_idx
    
    def degrade(self, name: str, reason: str = ""):
        """降低功能级别"""
        if name not in self.feature_configs:
            return
        
        levels = self.feature_configs[name]["levels"]
        current_level = self.feature_configs[name]["current_level"]
        current_idx = levels.index(current_level)
        
        if current_idx < len(levels) - 1:
            self.feature_configs[name]["current_level"] = levels[current_idx + 1]
            print(f"Degrading feature '{name}': {current_level} -> {levels[current_idx + 1]}. Reason: {reason}")
        else:
            print(f"Feature '{name}' already at lowest level: {levels[-1]}")


# 使用示例

# 模拟AI服务
@degrade_on_failure(
    fallback_func=lambda prompt: f"[Fallback] Processing: {prompt[:50]}...",
    fallback_value="[Fallback] Service unavailable",
    service_name="ai_service"
)
def call_ai_service(prompt: str, use_advanced: bool = True) -> str:
    """调用AI服务（可能失败）"""
    time.sleep(0.1)
    
    # 模拟高级AI服务失败
    if use_advanced and random.random() < 0.3:
        raise Exception("Advanced AI model temporarily unavailable")
    
    # 模拟基础AI服务
    return f"AI response for: {prompt[:30]}..."

@degrade_on_failure(
    fallback_value={"status": "degraded", "data": []},
    service_name="data_service"
)
def fetch_game_data(query: str) -> dict:
    """获取游戏数据（可能失败）"""
    time.sleep(0.1)
    
    if random.random() < 0.2:
        raise Exception("Database connection failed")
    
    return {"status": "success", "data": [{"id": 1, "name": "Sample"}]}


if __name__ == "__main__":
    print("=== 测试降级装饰器 ===")
    
    # 测试AI服务降级
    for i in range(10):
        result = call_ai_service(f"Task {i}", use_advanced=(i % 2 == 0))
        print(f"Result: {result}")
    
    print("\n=== 测试优雅降级管理器 ===")
    
    # 创建降级管理器
    degradation_manager = GracefulDegradationManager()
    
    # 注册功能及其降级级别
    degradation_manager.register_feature("ai_analysis", ["full", "basic", "minimal", "disabled"])
    
    print(f"Current level: {degradation_manager.get_level('ai_analysis')}")
    
    # 模拟连续失败，触发降级
    for i in range(5):
        print(f"\n--- Attempt {i+1} ---")
        degradation_manager.degrade("ai_analysis", f"Multiple failures detected")
        print(f"Current level: {degradation_manager.get_level('ai_analysis')}")