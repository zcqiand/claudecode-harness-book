from typing import Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import json

@dataclass
class LearningPattern:
    """学习模式"""
    pattern_id: str
    pattern_type: str  # difficulty/misconception/effective_strategy
    description: str
    frequency: int
    affected_topics: List[str]
    suggestion: str

@dataclass
class StudentProfile:
    """学生画像"""
    student_id: str
    learning_history: List[LearningRecord]
    strengths: List[str]
    weaknesses: List[str]
    preferred_learning_style: str  # visual/reading/practice
    typical_mistakes: Dict[str, List[str]]

class LearningAnalytics:
    """学习记录分析器：从学习记录中发现知识"""
    
    def __init__(self):
        self.patterns: List[LearningPattern] = []
        self.topic_difficulty: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            "attempted": 0, "passed": 0, "failed": 0
        })
        self.misconceptions: Dict[str, List[str]] = defaultdict(list)
        self.effective_strategies: Dict[str, List[str]] = defaultdict(list)
    
    def analyze_record(self, record: LearningRecord):
        """分析单条学习记录"""
        # 记录题目难度
        for exercise in record.exercises_completed:
            self.topic_difficulty[record.module_name]["attempted"] += 1
            # 简化：假设完成的练习都passed
            self.topic_difficulty[record.module_name]["passed"] += 1
        
        # 记录错误概念
        for qa in record.questions_asked:
            question = qa.get("question", "")
            # 简化分析：检查是否包含常见错误关键词
            error_keywords = ["为什么", "不懂", "不会", "错误"]
            for kw in error_keywords:
                if kw in question:
                    self.misconceptions[record.module_name].append(question)
                    break
    
    def analyze_records_batch(self, records: List[LearningRecord]):
        """批量分析学习记录"""
        for record in records:
            self.analyze_record(record)
        
        # 从分析结果中提取学习模式
        self._extract_patterns()
    
    def _extract_patterns(self):
        """从分析结果中提取学习模式"""
        # 提取难度模式
        for topic, stats in self.topic_difficulty.items():
            if stats["attempted"] > 0:
                pass_rate = stats["passed"] / stats["attempted"]
                if pass_rate < 0.6:
                    self.patterns.append(LearningPattern(
                        pattern_id=f"pattern-difficulty-{topic}",
                        pattern_type="difficulty",
                        description=f"{topic}是学习难点，通过率仅{pass_rate:.0%}",
                        frequency=stats["attempted"],
                        affected_topics=[topic],
                        suggestion=f"建议在{topic}前增加预备知识讲解"
                    ))
        
        # 提取错误概念模式
        for topic, questions in self.misconceptions.items():
            if len(questions) >= 3:
                # 找出共同的问题模式
                self.patterns.append(LearningPattern(
                    pattern_id=f"pattern-misconception-{topic}",
                    pattern_type="misconception",
                    description=f"{topic}相关的常见误解，共{len(questions)}次提问",
                    frequency=len(questions),
                    affected_topics=[topic],
                    suggestion="需要在讲解前先澄清这些误解"
                ))
    
    def get_patterns_for_topic(self, topic: str) -> List[LearningPattern]:
        """获取某个主题的学习模式"""
        return [p for p in self.patterns if topic in p.affected_topics]
    
    def get_difficulty_rating(self, topic: str) -> str:
        """获取主题难度评级"""
        stats = self.topic_difficulty.get(topic, {"attempted": 0, "passed": 0})
        if stats["attempted"] == 0:
            return "unknown"
        pass_rate = stats["passed"] / stats["attempted"]
        if pass_rate >= 0.8:
            return "easy"
        elif pass_rate >= 0.6:
            return "medium"
        else:
            return "hard"

class StudentPortraitUpdater:
    """学生画像更新器"""
    
    def __init__(self, analytics: LearningAnalytics):
        self.analytics = analytics
    
    def update_profile(self, student_id: str, 
                      records: List[LearningRecord]) -> StudentProfile:
        """更新学生画像"""
        # 分析学习记录
        self.analytics.analyze_records_batch(records)
        
        # 提取优势和劣势
        topic_scores = defaultdict(list)
        for record in records:
            if record.quiz_score is not None:
                topic_scores[record.module_name].append(record.quiz_score)
        
        strengths = []
        weaknesses = []
        for topic, scores in topic_scores.items():
            avg = sum(scores) / len(scores)
            if avg >= 80:
                strengths.append(topic)
            elif avg < 70:
                weaknesses.append(topic)
        
        # 识别典型错误
        typical_mistakes = {}
        for record in records:
            for qa in record.questions_asked:
                question = qa.get("question", "")
                topic = record.module_name
                if topic not in typical_mistakes:
                    typical_mistakes[topic] = []
                typical_mistakes[topic].append(question)
        
        return StudentProfile(
            student_id=student_id,
            learning_history=records,
            strengths=strengths,
            weaknesses=weaknesses,
            preferred_learning_style="reading",  # 简化：默认reading
            typical_mistakes=typical_mistakes
        )

# 使用示例
analytics = LearningAnalytics()
portrait_updater = StudentPortraitUpdater(analytics)

# 模拟学习记录
records = [
    LearningRecord(
        record_id="rec-001",
        student_id="student-001",
        course_id="python-basics-001",
        module_name="Python基础语法",
        start_time=datetime.now(),
        completion_status="completed",
        quiz_score=85.0,
        questions_asked=[
            {"question": "为什么变量名不能以数字开头？", "answer": "这是Python语法规则..."}
        ]
    ),
    LearningRecord(
        record_id="rec-002",
        student_id="student-001",
        course_id="python-oop-001",
        module_name="面向对象编程",
        start_time=datetime.now(),
        completion_status="completed",
        quiz_score=65.0,
        questions_asked=[
            {"question": "继承和多态有什么区别？", "answer": "继承是...多态是..."}
        ]
    )
]

# 更新学生画像
profile = portrait_updater.update_profile("student-001", records)

print("学生画像：")
print(f"  学生ID：{profile.student_id}")
print(f"  优势领域：{', '.join(profile.strengths)}")
print(f"  薄弱领域：{', '.join(profile.weaknesses)}")

print("\n学习模式：")
patterns = analytics.get_patterns_for_topic("面向对象编程")
for p in patterns:
    print(f"  [{p.pattern_type}] {p.description}")
    print(f"    建议：{p.suggestion}")

print("\n面向对象编程难度评级：")
rating = analytics.get_difficulty_rating("面向对象编程")
print(f"  {rating}")