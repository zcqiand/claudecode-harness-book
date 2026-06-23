from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json

@dataclass
class CourseContent:
    """课程内容"""
    course_id: str
    module_name: str
    topics: List[str]
    learning_objectives: List[str]
    difficulty_level: str  # beginner/intermediate/advanced
    estimated_duration: str
    prerequisites: List[str] = field(default_factory=list)
    resources: List[Dict[str, str]] = field(default_factory=list)

@dataclass
class LearningRecord:
    """学习记录"""
    record_id: str
    student_id: str
    course_id: str
    module_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    completion_status: str = "in_progress"  # in_progress/completed/abandoned
    exercises_completed: List[str] = field(default_factory=list)
    quiz_score: Optional[float] = None
    notes: str = ""
    questions_asked: List[Dict[str, str]] = field(default_factory=list)

class CourseKnowledgeRepository:
    """课程知识库：管理课程内容和学习记录"""
    
    def __init__(self):
        self.courses: Dict[str, CourseContent] = {}
        self.learning_records: Dict[str, List[LearningRecord]] = {}
        self.concept_map: Dict[str, Dict[str, Any]] = {}  # 概念图谱
        self.question_answer_pairs: List[Dict[str, str]] = []
    
    def add_course(self, course: CourseContent):
        """添加课程"""
        self.courses[course.course_id] = course
        # 更新概念图谱
        for topic in course.topics:
            if topic not in self.concept_map:
                self.concept_map[topic] = {
                    "courses": [],
                    "prerequisites": [],
                    "related_concepts": []
                }
            self.concept_map[topic]["courses"].append(course.course_id)
    
    def record_learning(self, record: LearningRecord):
        """记录学习过程"""
        student_id = record.student_id
        if student_id not in self.learning_records:
            self.learning_records[student_id] = []
        self.learning_records[student_id].append(record)
        
        # 从学习记录中提取问题-答案对
        for qa in record.questions_asked:
            self.question_answer_pairs.append({
                "question": qa.get("question", ""),
                "answer": qa.get("answer", ""),
                "topic": record.module_name,
                "student_id": student_id
            })
    
    def get_course_knowledge(self, course_id: str) -> Dict[str, Any]:
        """获取课程的完整知识"""
        course = self.courses.get(course_id)
        if not course:
            return {}
        
        # 构建课程知识结构
        knowledge = {
            "course_info": {
                "course_id": course.course_id,
                "module_name": course.module_name,
                "difficulty": course.difficulty_level,
                "duration": course.estimated_duration
            },
            "topics": course.topics,
            "learning_objectives": course.learning_objectives,
            "prerequisites": course.prerequisites,
            "resources": course.resources,
            "related_courses": self._find_related_courses(course_id),
            "common_questions": self._find_common_questions(course.module_name),
            "teaching_tips": self._generate_teaching_tips(course)
        }
        
        return knowledge
    
    def _find_related_courses(self, course_id: str) -> List[str]:
        """查找相关课程"""
        course = self.courses.get(course_id)
        if not course:
            return []
        
        related = []
        for cid, c in self.courses.items():
            if cid == course_id:
                continue
            # 共享主题的课程为相关课程
            shared_topics = set(c.topics) & set(course.topics)
            if shared_topics:
                related.append({
                    "course_id": cid,
                    "module_name": c.module_name,
                    "shared_topics": list(shared_topics)
                })
        return related
    
    def _find_common_questions(self, module_name: str) -> List[Dict[str, str]]:
        """查找常见问题"""
        common_qs = []
        for qa in self.question_answer_pairs:
            if qa.get("topic") == module_name:
                common_qs.append({
                    "question": qa.get("question"),
                    "answer": qa.get("answer")
                })
        # 按频率排序，返回top 10
        return common_qs[:10]
    
    def _generate_teaching_tips(self, course: CourseContent) -> List[str]:
        """生成教学建议"""
        tips = []
        
        # 基于难度级别生成建议
        if course.difficulty_level == "beginner":
            tips.append("使用具体的代码示例，避免抽象解释")
            tips.append("增加互动环节，及时确认学生理解")
        elif course.difficulty_level == "intermediate":
            tips.append("引导学生思考为什么，而不只是怎么做")
            tips.append("增加错误案例分析，帮助学生避免常见陷阱")
        else:  # advanced
            tips.append("鼓励学生自己探索和总结")
            tips.append("提供真实项目案例，增强实践性")
        
        # 基于课程内容生成建议
        for topic in course.topics:
            if "面向对象" in topic:
                tips.append("使用类比帮助理解抽象概念")
            elif "并发" in topic:
                tips.append("通过图示解释线程交互")
        
        return tips
    
    def analyze_student_progress(self, student_id: str) -> Dict[str, Any]:
        """分析学生学习进度"""
        records = self.learning_records.get(student_id, [])
        if not records:
            return {"status": "no_records"}
        
        total_courses = len(self.courses)
        completed_courses = len([r for r in records if r.completion_status == "completed"])
        in_progress_courses = len([r for r in records if r.completion_status == "in_progress"])
        
        # 计算平均完成率
        completion_rates = []
        for record in records:
            if record.quiz_score is not None:
                completion_rates.append(record.quiz_score)
        
        avg_score = sum(completion_rates) / len(completion_rates) if completion_rates else 0
        
        # 识别薄弱环节
        topic_strengths = {}
        for record in records:
            topic = record.module_name
            if record.quiz_score is not None:
                if topic not in topic_strengths:
                    topic_strengths[topic] = []
                topic_strengths[topic].append(record.quiz_score)
        
        weaknesses = []
        for topic, scores in topic_strengths.items():
            avg = sum(scores) / len(scores)
            if avg < 70:
                weaknesses.append(topic)
        
        return {
            "student_id": student_id,
            "total_courses": total_courses,
            "completed_courses": completed_courses,
            "in_progress_courses": in_progress_courses,
            "completion_rate": (completed_courses / total_courses * 100) if total_courses > 0 else 0,
            "average_score": avg_score,
            "strengths": [t for t, s in topic_strengths.items() if sum(s)/len(s) >= 80],
            "weaknesses": weaknesses
        }

# 使用示例
repo = CourseKnowledgeRepository()

# 添加课程
python_basics = CourseContent(
    course_id="python-basics-001",
    module_name="Python基础语法",
    topics=["变量", "数据类型", "控制流", "函数"],
    learning_objectives=["理解变量的概念", "掌握基本数据类型", "能用控制流编写简单程序"],
    difficulty_level="beginner",
    estimated_duration="2周",
    prerequisites=[],
    resources=[
        {"type": "video", "url": "https://example.com/python-basics"},
        {"type": "exercise", "url": "https://example.com/python-exercises"}
    ]
)
repo.add_course(python_basics)

# 模拟学习记录
record = LearningRecord(
    record_id="rec-001",
    student_id="student-001",
    course_id="python-basics-001",
    module_name="Python基础语法",
    start_time=datetime.now(),
    completion_status="completed",
    quiz_score=85.0,
    questions_asked=[
        {"question": "什么是装饰器？", "answer": "装饰器是一个接收函数作为输入并返回增强版函数的函数..."}
    ]
)
repo.record_learning(record)

# 获取课程知识
print("课程知识：")
knowledge = repo.get_course_knowledge("python-basics-001")
print(json.dumps(knowledge, ensure_ascii=False, indent=2))

# 分析学习进度
print("\n学生学习进度分析：")
progress = repo.analyze_student_progress("student-001")
print(json.dumps(progress, ensure_ascii=False, indent=2))