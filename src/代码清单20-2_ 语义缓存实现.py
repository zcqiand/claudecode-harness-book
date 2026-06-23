from typing import Dict, Any, Optional, Tuple
import hashlib
import json
import time
from dataclasses import dataclass, field

@dataclass
class CacheEntry:
    """缓存条目"""
    key: str
    response: Dict[str, Any]
    created_at: float
    last_accessed: float
    hit_count: int = 0
    tokens_saved: int = 0  # 估计节省的Token数

class SemanticCache:
    """语义缓存：基于Prompt语义的缓存"""
    
    def __init__(self, ttl_seconds: int = 3600, similarity_threshold: float = 0.95):
        self.cache: Dict[str, CacheEntry] = {}
        self.ttl_seconds = ttl_seconds
        self.similarity_threshold = similarity_threshold
        self.stats = {
            "hits": 0,
            "misses": 0,
            "tokens_saved": 0
        }
    
    def _normalize_prompt(self, prompt: str) -> str:
        """规范化Prompt用于缓存键生成"""
        # 移除空格、换行，统一大小写
        normalized = ' '.join(prompt.split()).lower()
        return normalized
    
    def _generate_cache_key(self, prompt: str, model: str) -> str:
        """生成缓存键"""
        normalized = self._normalize_prompt(prompt)
        content = f"{model}:{normalized}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def _estimate_tokens(self, text: str) -> int:
        """估算Token数（简单估算，中英文混合）"""
        # 粗略估算：中文每个字约1.5 Token，英文每个词约1.3 Token
        chinese_chars = sum(1 for c in text if '一' <= c <= '鿿')
        english_words = len([w for w in text.split() if w.isascii()])
        return int(chinese_chars * 1.5 + english_words * 1.3)
    
    def get(self, prompt: str, model: str) -> Optional[Dict[str, Any]]:
        """获取缓存的响应"""
        cache_key = self._generate_cache_key(prompt, model)
        
        if cache_key not in self.cache:
            self.stats["misses"] += 1
            return None
        
        entry = self.cache[cache_key]
        
        # 检查是否过期
        if time.time() - entry.created_at > self.ttl_seconds:
            del self.cache[cache_key]
            self.stats["misses"] += 1
            return None
        
        # 更新访问统计
        entry.last_accessed = time.time()
        entry.hit_count += 1
        self.stats["hits"] += 1
        self.stats["tokens_saved"] += entry.tokens_saved
        
        return entry.response
    
    def set(self, prompt: str, model: str, response: Dict[str, Any], 
            input_tokens: int, output_tokens: int):
        """设置缓存"""
        cache_key = self._generate_cache_key(prompt, model)
        
        # 估算节省的Token数（假设响应长度与输入相近）
        estimated_tokens = input_tokens + output_tokens
        
        self.cache[cache_key] = CacheEntry(
            key=cache_key,
            response=response,
            created_at=time.time(),
            last_accessed=time.time(),
            hit_count=0,
            tokens_saved=estimated_tokens
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        total_requests = self.stats["hits"] + self.stats["misses"]
        hit_rate = self.stats["hits"] / total_requests if total_requests > 0 else 0
        
        return {
            "hit_rate": f"{hit_rate:.2%}",
            "total_hits": self.stats["hits"],
            "total_misses": self.stats["misses"],
            "tokens_saved": self.stats["tokens_saved"],
            "cache_size": len(self.cache)
        }
    
    def clear_expired(self):
        """清除过期缓存"""
        now = time.time()
        expired_keys = [
            key for key, entry in self.cache.items()
            if now - entry.created_at > self.ttl_seconds
        ]
        for key in expired_keys:
            del self.cache[key]
        return len(expired_keys)

# 使用示例
cache = SemanticCache(ttl_seconds=3600)

# 模拟API调用
def cached_api_call(prompt: str, model: str, api_func: callable) -> Dict[str, Any]:
    """带缓存的API调用包装器"""
    cached = cache.get(prompt, model)
    if cached:
        print(f"[缓存命中] 复用之前的响应")
        return cached
    
    print(f"[缓存未命中] 调用API")
    response = api_func(prompt, model)
    
    # 假设我们知道实际的Token消耗
    cache.set(prompt, model, response, input_tokens=5000, output_tokens=1000)
    
    return response

# 测试缓存
def mock_api(prompt: str, model: str) -> Dict[str, Any]:
    return {"response": f"Mock response for: {prompt[:50]}...", "model": model}

# 第一次调用
print("=== 第一次调用 ===")
result1 = cached_api_call("分析这段Python代码的性能问题", "claude-sonnet-4-5", mock_api)

# 相同Prompt第二次调用
print("\n=== 第二次调用（相同Prompt） ===")
result2 = cached_api_call("分析这段Python代码的性能问题", "claude-sonnet-4-5", mock_api)

# 相似但不同的Prompt
print("\n=== 第三次调用（相似Prompt） ===")
result3 = cached_api_call("分析这段JavaScript代码的性能问题", "claude-sonnet-4-5", mock_api)

# 查看缓存统计
print("\n=== 缓存统计 ===")
stats = cache.get_stats()
for key, value in stats.items():
    print(f"  {key}: {value}")