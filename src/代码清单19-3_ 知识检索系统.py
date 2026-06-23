from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
import re

@dataclass
class SearchQuery:
    """搜索查询"""
    keywords: List[str] = field(default_factory=list)
    knowledge_types: List[KnowledgeType] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    date_range: Optional[tuple] = None  # (start, end)
    source: Optional[KnowledgeSource] = None
    confidence_threshold: float = 0.0

@dataclass
class SearchResult:
    """搜索结果"""
    entry: KnowledgeEntry
    relevance_score: float
    match_reasons: List[str] = field(default_factory=list)

class KnowledgeRetriever:
    """知识检索器"""
    
    def __init__(self, knowledge_base: KnowledgeBase, 
                 knowledge_graph: KnowledgeGraph):
        self.kb = knowledge_base
        self.kg = knowledge_graph
        self.query_expansion_rules = self._build_query_expansion_rules()
    
    def _build_query_expansion_rules(self) -> Dict[str, List[str]]:
        """构建查询扩展规则"""
        return {
            "缓存": ["cache", "redis", "lru", "淘汰策略"],
            "性能": ["performance", "优化", "延迟", "吞吐量"],
            "安全": ["security", "认证", "授权", "加密"],
            "数据库": ["database", "sql", "nosql", "索引"]
        }
    
    def expand_query(self, query: str) -> List[str]:
        """扩展查询词"""
        expanded = [query]
        for key, synonyms in self.query_expansion_rules.items():
            if key in query:
                expanded.extend(synonyms)
        return list(set(expanded))
    
    def calculate_relevance(self, entry: KnowledgeEntry, 
                           query: SearchQuery) -> tuple[float, List[str]]:
        """计算相关性得分"""
        score = 0.0
        reasons = []
        
        # 关键词匹配
        query_words = query.keywords + self.expand_query(" ".join(query.keywords))
        for word in query_words:
            if word.lower() in entry.title.lower():
                score += 3.0
                reasons.append(f"标题匹配：{word}")
            if word.lower() in entry.content.lower():
                score += 1.0
                reasons.append(f"内容包含：{word}")
        
        # 类型匹配
        if query.knowledge_types and entry.knowledge_type in query.knowledge_types:
            score += 2.0
            reasons.append(f"类型匹配：{entry.knowledge_type.value}")
        
        # 标签匹配
        if query.tags:
            matching_tags = set(entry.tags) & set(query.tags)
            if matching_tags:
                score += 1.5 * len(matching_tags)
                reasons.append(f"标签匹配：{matching_tags}")
        
        # 置信度
        score *= entry.confidence
        
        # 来源权重
        if query.source and entry.source == query.source:
            score *= 1.2
            reasons.append("来源匹配")
        
        return score, reasons
    
    def retrieve(self, query: SearchQuery, limit: int = 10) -> List[SearchResult]:
        """检索知识"""
        results = []
        
        # 初步过滤
        candidate_entries = list(self.kb.entries.values())
        
        if query.knowledge_types:
            candidate_entries = [
                e for e in candidate_entries 
                if e.knowledge_type in query.knowledge_types
            ]
        
        if query.tags:
            candidate_entries = [
                e for e in candidate_entries
                if any(tag in e.tags for tag in query.tags)
            ]
        
        if query.source:
            candidate_entries = [
                e for e in candidate_entries
                if e.source == query.source
            ]
        
        if query.confidence_threshold > 0:
            candidate_entries = [
                e for e in candidate_entries
                if e.confidence >= query.confidence_threshold
            ]
        
        # 计算相关性
        for entry in candidate_entries:
            score, reasons = self.calculate_relevance(entry, query)
            if score > 0:
                results.append(SearchResult(
                    entry=entry,
                    relevance_score=score,
                    match_reasons=reasons
                ))
        
        # 排序并返回top N
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        return results[:limit]
    
    def retrieve_with_context(self, query: SearchQuery, 
                            context: Dict[str, Any]) -> List[SearchResult]:
        """带上下文的检索：考虑问题场景"""
        # 获取初步结果
        results = self.retrieve(query)
        
        # 如果上下文中有问题ID，添加相关解决方案
        if "problem_id" in context:
            solution_ids = self.kg.get_solutions(context["problem_id"])
            for entry_id in solution_ids:
                if entry_id in self.kb.entries:
                    entry = self.kb.entries[entry_id]
                    results.append(SearchResult(
                        entry=entry,
                        relevance_score=5.0,  # 高权重
                        match_reasons=["相关解决方案"]
                    ))
        
        # 重新排序
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        return results[:query.keywords[0] if query.keywords else ""]

# 使用示例
kb = KnowledgeBase()
graph = KnowledgeGraph()
retriever = KnowledgeRetriever(kb, graph)

# 检索示例
query = SearchQuery(
    keywords=["缓存", "性能"],
    knowledge_types=[KnowledgeType.TECHNICAL],
    tags=["performance"]
)

print("检索'缓存'相关技术知识：")
results = retriever.retrieve(query, limit=5)
for r in results:
    print(f"\n{r.entry.title}")
    print(f"  相关度：{r.relevance_score:.2f}")
    print(f"  匹配原因：{', '.join(r.match_reasons)}")