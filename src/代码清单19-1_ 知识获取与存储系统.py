from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum
import json
import time
from datetime import datetime

class KnowledgeType(Enum):
    """知识类型枚举"""
    PROCEDURAL = "procedural"      # 流程知识
    TECHNICAL = "technical"         # 技术知识
    BUSINESS = "business"           # 业务知识
    EXPERIENCE = "experience"      # 经验知识
    DECISION = "decision"          # 决策知识

class KnowledgeSource(Enum):
    """知识来源枚举"""
    CODE_COMMIT = "code_commit"     # 代码提交
    CHAT_MESSAGE = "chat_message"   # 聊天记录
    MEETING_NOTES = "meeting_notes" # 会议纪要
    DOCUMENT = "document"          # 文档
    EMAIL = "email"                # 邮件
    MANUAL = "manual"               # 手动录入

@dataclass
class KnowledgeEntry:
    """知识条目"""
    entry_id: str                  # 知识条目ID
    title: str                      # 知识标题
    content: str                    # 知识内容
    knowledge_type: KnowledgeType    # 知识类型
    source: KnowledgeSource         # 知识来源
    source_id: str                 # 来源标识（如commit hash）
    tags: List[str] = field(default_factory=list)  # 标签
    related_entries: List[str] = field(default_factory=list)  # 关联条目
    metadata: Dict[str, Any] = field(default_factory=dict)  # 元数据
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    author: str = ""                # 作者
    confidence: float = 1.0        # 置信度（0-1）
    verification_status: str = "pending"  # 验证状态

@dataclass
class KnowledgeExtractor:
    """知识提取器基类"""
    source_type: KnowledgeSource
    
    def extract(self, raw_content: Any) -> List[KnowledgeEntry]:
        """从原始内容中提取知识"""
        raise NotImplementedError
    
    def clean(self, content: str) -> str:
        """清洗知识内容"""
        # 去除HTML标签
        content = content.replace("<[^>]+>", "")
        # 去除多余空白
        content = " ".join(content.split())
        return content

class CodeCommitExtractor(KnowledgeExtractor):
    """代码提交知识提取器"""
    
    def __init__(self):
        super().__init__(KnowledgeSource.CODE_COMMIT)
    
    def extract(self, raw_content: Dict[str, Any]) -> List[KnowledgeEntry]:
        """从代码提交中提取知识"""
        entries = []
        
        commit_hash = raw_content.get("hash", "")
        commit_message = raw_content.get("message", "")
        diff = raw_content.get("diff", "")
        files_changed = raw_content.get("files_changed", [])
        
        # 从提交信息中提取关键决策
        if "决策" in commit_message or "技术选型" in commit_message:
            entry = KnowledgeEntry(
                entry_id=f"commit-{commit_hash[:8]}",
                title=f"代码决策：{commit_message[:50]}",
                content=commit_message,
                knowledge_type=KnowledgeType.DECISION,
                source=self.source_type,
                source_id=commit_hash,
                tags=["代码决策", "技术选型"],
                metadata={
                    "files_changed": files_changed,
                    "diff_length": len(diff)
                }
            )
            entries.append(entry)
        
        # 从代码变更中提取技术知识
        if "新增" in commit_message or "实现" in commit_message:
            entry = KnowledgeEntry(
                entry_id=f"commit-tech-{commit_hash[:8]}",
                title=f"技术实现：{commit_message[:50]}",
                content=f"变更文件：{', '.join(files_changed)}\n\n{diff[:500]}",
                knowledge_type=KnowledgeType.TECHNICAL,
                source=self.source_type,
                source_id=commit_hash,
                tags=["技术实现", "代码变更"],
                metadata={
                    "files_changed": files_changed
                }
            )
            entries.append(entry)
        
        return entries

class MeetingNotesExtractor(KnowledgeExtractor):
    """会议纪要知识提取器"""
    
    def __init__(self):
        super().__init__(KnowledgeSource.MEETING_NOTES)
    
    def extract(self, raw_content: Dict[str, Any]) -> List[KnowledgeEntry]:
        """从会议纪要中提取知识"""
        entries = []
        
        meeting_title = raw_content.get("title", "")
        participants = raw_content.get("participants", [])
        decisions = raw_content.get("decisions", [])
        action_items = raw_content.get("action_items", [])
        meeting_date = raw_content.get("date", "")
        
        # 提取决策知识
        for decision in decisions:
            entry = KnowledgeEntry(
                entry_id=f"decision-{meeting_date}-{len(entries)}",
                title=f"会议决策：{decision.get('title', '')[:50]}",
                content=decision.get("description", ""),
                knowledge_type=KnowledgeType.DECISION,
                source=self.source_type,
                source_id=meeting_title,
                tags=["会议决策", "团队共识"],
                metadata={
                    "participants": participants,
                    "meeting_date": meeting_date
                }
            )
            entries.append(entry)
        
        # 提取流程知识（行动项）
        if action_items:
            entry = KnowledgeEntry(
                entry_id=f"process-{meeting_date}",
                title=f"待办事项：{meeting_title}",
                content="\n".join([
                    f"- {item.get('task', '')} (负责人: {item.get('owner', '')})"
                    for item in action_items
                ]),
                knowledge_type=KnowledgeType.PROCEDURAL,
                source=self.source_type,
                source_id=meeting_title,
                tags=["待办事项", "任务分配"],
                metadata={
                    "participants": participants,
                    "meeting_date": meeting_date
                }
            )
            entries.append(entry)
        
        return entries

class KnowledgeBase:
    """知识库主类"""
    
    def __init__(self):
        self.entries: Dict[str, KnowledgeEntry] = {}
        self.type_index: Dict[KnowledgeType, List[str]] = {
            kt: [] for kt in KnowledgeType
        }
        self.tag_index: Dict[str, List[str]] = {}
        self.source_index: Dict[KnowledgeSource, List[str]] = {
            ks: [] for ks in KnowledgeSource
        }
        self.extractors: Dict[KnowledgeSource, KnowledgeExtractor] = {
            KnowledgeSource.CODE_COMMIT: CodeCommitExtractor(),
            KnowledgeSource.MEETING_NOTES: MeetingNotesExtractor()
        }
    
    def add_entry(self, entry: KnowledgeEntry):
        """添加知识条目"""
        self.entries[entry.entry_id] = entry
        
        # 更新类型索引
        self.type_index[entry.knowledge_type].append(entry.entry_id)
        
        # 更新标签索引
        for tag in entry.tags:
            if tag not in self.tag_index:
                self.tag_index[tag] = []
            self.tag_index[tag].append(entry.entry_id)
        
        # 更新来源索引
        self.source_index[entry.source].append(entry.entry_id)
    
    def add_from_raw(self, source: KnowledgeSource, raw_content: Any):
        """从原始内容添加知识"""
        extractor = self.extractors.get(source)
        if extractor:
            entries = extractor.extract(raw_content)
            for entry in entries:
                self.add_entry(entry)
    
    def search_by_type(self, knowledge_type: KnowledgeType) -> List[KnowledgeEntry]:
        """按类型搜索知识"""
        entry_ids = self.type_index.get(knowledge_type, [])
        return [self.entries[eid] for eid in entry_ids if eid in self.entries]
    
    def search_by_tags(self, tags: List[str]) -> List[KnowledgeEntry]:
        """按标签搜索知识"""
        result_ids = set()
        for tag in tags:
            ids = self.tag_index.get(tag, [])
            result_ids.update(ids)
        return [self.entries[eid] for eid in result_ids if eid in self.entries]
    
    def search_by_keyword(self, keyword: str) -> List[KnowledgeEntry]:
        """按关键词搜索知识"""
        results = []
        keyword_lower = keyword.lower()
        for entry in self.entries.values():
            if (keyword_lower in entry.title.lower() or 
                keyword_lower in entry.content.lower()):
                results.append(entry)
        return results

# 使用示例
kb = KnowledgeBase()

# 从代码提交添加知识
commit_data = {
    "hash": "abc123def456",
    "message": "决策：采用Redis作为缓存层，提升查询性能10倍",
    "diff": "+ redis_client.get(key)\n+ return cache_data",
    "files_changed": ["cache_service.py", "redis_client.py"]
}
kb.add_from_raw(KnowledgeSource.CODE_COMMIT, commit_data)

# 从会议纪要添加知识
meeting_data = {
    "title": "架构评审会议",
    "date": "2026-06-15",
    "participants": ["张三", "李四", "王五"],
    "decisions": [
        {"title": "缓存策略", "description": "采用Redis+LruCache二级缓存"}
    ],
    "action_items": [
        {"task": "实现Redis缓存层", "owner": "张三"},
        {"task": "编写缓存使用文档", "owner": "李四"}
    ]
}
kb.add_from_raw(KnowledgeSource.MEETING_NOTES, meeting_data)

# 搜索知识
print("按类型搜索决策知识：")
decisions = kb.search_by_type(KnowledgeType.DECISION)
for d in decisions:
    print(f"  - {d.title}")

print("\n按标签搜索：")
results = kb.search_by_tags(["代码决策"])
for r in results:
    print(f"  - {r.title}")