import time
import random
from functools import wraps
from typing import Callable, Any, Optional, Type, Tuple, List
from dataclasses import dataclass

@dataclass
class RetryConfig:
    """重试配置"""
    max_attempts: int = 3           # 最大重试次数
    base_delay: float = 1.0         # 基础延迟（秒）
    max_delay: float = 60.0         # 最大延迟（秒）
    exponential_base: float = 2.0  # 指数退避基数
    jitter: bool = True             # 是否添加随机抖动
    retry_on: Tuple[Type[Exception], ...] = (Exception,)  # 需要重试的异常类型

class RetryExhaustedError(Exception):
    """重试次数耗尽异常"""
    def __init__(self, attempts: int, last_exception: Exception):
        self.attempts = attempts
        self.last_exception = last_exception
        super().__init__(f"Retry exhausted after {attempts} attempts. Last error: {last_exception}")

def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    retry_on: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable[[int, Exception], None]] = None
):
    """
    重试装饰器
    
    Args:
        max_attempts: 最大重试次数
        base_delay: 基础延迟（秒）
        max_delay: 最大延迟（秒）
        exponential_base: 指数退避基数
        jitter: 是否添加随机抖动（避免多实例同时重试）
        retry_on: 需要重试的异常类型元组
        on_retry: 每次重试前调用的回调函数
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except retry_on as e:
                    last_exception = e
                    
                    if attempt == max_attempts:
                        raise RetryExhaustedError(max_attempts, last_exception)
                    
                    # 计算延迟时间
                    delay = min(base_delay * (exponential_base ** (attempt - 1)), max_delay)
                    
                    # 添加随机抖动
                    if jitter:
                        delay = delay * (0.5 + random.random() * 0.5)
                    
                    print(f"Attempt {attempt} failed: {e}. Retrying in {delay:.2f}s...")
                    
                    if on_retry:
                        on_retry(attempt, e)
                    
                    time.sleep(delay)
            
            # 这行代码理论上不会执行，但为了安全起见
            raise RetryExhaustedError(max_attempts, last_exception or Exception("Unknown error"))
        
        return wrapper
    return decorator

def retry_with_validation(
    validator: Callable[[Any], bool],
    validation_error: str = "Validation failed",
    max_attempts: int = 3,
    base_delay: float = 1.0,
    retry_on: Tuple[Type[Exception], ...] = (Exception,)
):
    """
    带验证的重试装饰器
    
    Args:
        validator: 验证函数，接收函数返回值，返回True表示验证通过
        validation_error: 验证失败时的错误信息
        max_attempts: 最大重试次数
        base_delay: 基础延迟（秒）
        retry_on: 需要重试的异常类型
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    
                    # 验证结果
                    if validator(result):
                        return result
                    else:
                        if attempt == max_attempts:
                            raise ValueError(f"{validation_error} after {max_attempts} attempts")
                        print(f"Validation failed on attempt {attempt}. Retrying...")
                        time.sleep(base_delay)
                        
                except retry_on as e:
                    last_exception = e
                    if attempt == max_attempts:
                        raise RetryExhaustedError(max_attempts, last_exception)
                    print(f"Attempt {attempt} raised exception: {e}. Retrying...")
                    time.sleep(base_delay)
            
            raise RetryExhaustedError(max_attempts, last_exception or Exception("Unknown error"))
        
        return wrapper
    return decorator


# 使用示例：模拟AI任务执行

class AIContextPollutionError(Exception):
    """上下文污染导致的错误（模拟）"""
    pass

class NetworkError(Exception):
    """网络错误（模拟）"""
    pass

@retry(
    max_attempts=5,
    base_delay=0.5,
    max_delay=10.0,
    retry_on=(NetworkError, AIContextPollutionError),
    on_retry=lambda attempt, e: print(f"  -> Retry callback: attempt {attempt}, error: {e}")
)
def execute_ai_task(task_description: str, use_clean_context: bool = False) -> str:
    """
    模拟AI任务执行
    当use_clean_context=False时，有30%概率触发上下文污染错误
    """
    # 模拟网络延迟
    time.sleep(0.1)
    
    # 模拟随机失败
    if not use_clean_context and random.random() < 0.3:
        raise AIContextPollutionError("Context pollution detected in AI response")
    
    # 模拟网络波动
    if random.random() < 0.1:
        raise NetworkError("Network temporarily unavailable")
    
    return f"AI task completed: {task_description}"

# 带验证的重试示例
def validate_ai_output(output: str) -> bool:
    """验证AI输出是否包含必要元素"""
    required_elements = ["result", "analysis", "conclusion"]
    return all(elem in output.lower() for elem in required_elements)

@retry_with_validation(
    validator=validate_ai_output,
    validation_error="AI output missing required elements",
    max_attempts=3
)
def execute_validated_ai_task(task: str) -> str:
    """执行需要验证的AI任务"""
    time.sleep(0.1)
    
    # 模拟AI生成不完整输出
    if random.random() < 0.5:
        return f"AI analysis for: {task}"
    else:
        return f"AI task completed: {task}\nResult: success\nAnalysis: findings\nConclusion: proceed"


if __name__ == "__main__":
    print("=== 测试重试装饰器 ===")
    
    # 测试基本的重试功能
    try:
        result = execute_ai_task("Analyze game balance", use_clean_context=False)
        print(f"Success: {result}")
    except RetryExhaustedError as e:
        print(f"Failed after retries: {e}")
    
    print("\n=== 测试带验证的重试 ===")
    
    # 测试带验证的重试
    for i in range(5):
        try:
            result = execute_validated_ai_task(f"Task {i}")
            print(f"Success: {result}")
        except (RetryExhaustedError, ValueError) as e:
            print(f"Failed: {e}")