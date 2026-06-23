from typing import List, Dict, Any, Set
from dataclasses import dataclass, field
import json

class KnowledgeRelation(Enum):
    """知识关系类型"""
    IS_PREREQUISITE_OF = "is_prerequisite_of"  # 前置知识
    RELATED_TO = "related_to"                   # 相关知识
    CONTRADICTS = "contradicts"                # 对立知识
    IS_EXAMPLE_OF = "is_example_of"            # 是...的例子
    IS_SOLUTION_OF = "is_solution_of"         # 是...的解决方案

@dataclass
class KnowledgeGraph:
    """知识图谱：管理知识之间的关系"""
    
    def __init__(self):
        self.relations: Dict[str, Dict[str, Set[KnowledgeRelation]]] = {}
        # entry_id -> {target_id -> {relation_types}}
    
    def add_relation(self, source_id: str, target_id: str, 
                    relation: KnowledgeRelation):
        """添加知识关系"""
        if source_id not in self.relations:
            self.relations[source_id] = {}
        if target_id not in self.relations[source_id]:
            self.relations[source_id][target_id] = set()
        self.relations[source_id][target_id].add(relation)
    
    def get_related(self, entry_id: str, 
                   relation: KnowledgeRelation = None) -> List[Dict[str, Any]]:
        """获取相关知识"""
        if entry_id not in self.relations:
            return []
        
        related = []
        for target_id, relations in self.relations[entry_id].items():
            if relation is None or relation in relations:
                for rel in relations:
                    related.append({
                        "target_id": target_id,
                        "relation": rel
                    })
        return related
    
    def get_prerequisites(self, entry_id: str) -> List[str]:
        """获取前置知识"""
        related = self.get_related(entry_id, KnowledgeRelation.IS_PREREQUISITE_OF)
        return [r["target_id"] for r in related]
    
    def get_solutions(self, problem_id: str) -> List[str]:
        """获取问题的解决方案"""
        related = self.get_related(problem_id, KnowledgeRelation.IS_SOLUTION_OF)
        return [r["target_id"] for r in related]

class KnowledgeTaxonomy:
    """知识分类体系"""
    
    # 技术域分类
    TECHNICAL_DOMAINS = {
        "frontend": "前端",
        "backend": "后端",
        "database": "数据库",
        "devops": "运维",
        "security": "安全",
        "performance": "性能",
        "architecture": "架构"
    }
    
    # 业务域分类
    BUSINESS_DOMAINS = {
        "user": "用户",
        "order": "订单",
        "payment": "支付",
        "content": "内容",
        "search": "搜索",
        "notification": "通知"
    }
    
    # 问题域分类
    PROBLEM_DOMAINS = {
        "bug": "缺陷",
        "optimization": "优化",
        "migration": "迁移",
        "integration": "集成",
        "documentation": "文档"
    }
    
    @classmethod
    def get_all_tags(cls) -> List[str]:
        """获取所有可用的标签"""
        all_tags = []
        all_tags.extend(list(cls.TECHNICAL_DOMAINS.keys()))
        all_tags.extend(list(cls.BUSINESS_DOMAINS.keys()))
        all_tags.extend(list(cls.PROBLEM_DOMAINS.keys()))
        return all_tags
    
    @classmethod
    def suggest_tags(cls, content: str, title: str) -> List[str]:
        """根据内容建议标签"""
        suggestions = []
        content_lower = (content + title).lower()
        
        # 检查技术域
        for domain, name in cls.TECHNICAL_DOMAINS.items():
            if domain in content_lower or name in content_lower:
                suggestions.append(domain)
        
        # 检查业务域
        for domain, name in cls.BUSINESS_DOMAINS.items():
            if domain in content_lower or name in content_lower:
                suggestions.append(domain)
        
        # 检查问题域
        for domain, name in cls.PROBLEM_DOMAINS.items():
            if domain in content_lower or name in content_lower:
                suggestions.append(domain)
        
        return suggestions[:5]  # 最多返回5个标签

# 使用示例
taxonomy = KnowledgeTaxonomy()
graph = KnowledgeGraph()

# 模拟知识条目
redis_cache_entry_id = "entry-redis-cache"
lru_cache_entry_id = "entry-lru-cache"
cache_eviction_entry_id = "entry-cache-eviction"

# 建立知识关联
graph.add_relation(redis_cache_entry_id, lru_cache_entry_id, 
                 KnowledgeRelation.RELATED_TO)
graph.add_relation(redis_cache_entry_id, cache_eviction_entry_id,
                 KnowledgeRelation.IS_PREREQUISITE_OF)

# 查询关联知识
print("Redis缓存的相关知识：")
related = graph.get_related(redis_cache_entry_id)
for r in related:
    print(f"  - {r['target_id']} ({r['relation'].value})")

print("\n学习Redis缓存的前置知识：")
prereqs = graph.get_prerequisites(redis_cache_entry_id)
for p in prereqs:
    print(f"  - {p}")

print("\n建议标签：")
tags = taxonomy.suggest_tags(
    "使用Redis作为缓存层，采用LRU淘汰策略",
    "Redis缓存实现方案"
)
print(f"  {tags}")