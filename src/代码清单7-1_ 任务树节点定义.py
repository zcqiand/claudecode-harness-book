"""
任务树节点
用数据结构描述任务分解的树形结构
"""

from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"      # 等待中
    RUNNING = "running"      # 执行中
    WAITING = "waiting"      # 等待依赖完成
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"       # 失败


@dataclass
class TaskNode:
    """
    任务树节点
    代表任务树中的一个任务
    """
    task_id: str                    # 任务唯一标识
    name: str                       # 任务名称
    description: str                # 任务描述
    status: TaskStatus = TaskStatus.PENDING  # 当前状态
    parent_id: Optional[str] = None # 父任务ID（None表示根节点）
    children_ids: List[str] = field(default_factory=list)  # 子任务ID列表
    dependencies: List[str] = field(default_factory=list)   # 依赖任务ID列表
    output: Optional[dict] = None   # 任务输出
    error: Optional[str] = None     # 错误信息

    def can_execute(self, completed_tasks: set[str]) -> bool:
        """
        检查任务是否可以执行
        条件：所有依赖任务都已完成
        """
        if self.status != TaskStatus.PENDING:
            return False
        return all(dep_id in completed_tasks for dep_id in self.dependencies)


@dataclass
class TaskTree:
    """
    任务树
    管理所有任务节点和它们的关系
    """
    nodes: dict[str, TaskNode] = field(default_factory=dict)
    root_id: Optional[str] = None

    def add_task(self, task: TaskNode):
        """添加任务节点"""
        self.nodes[task.task_id] = task
        if task.parent_id is None:
            self.root_id = task.task_id

    def get_task(self, task_id: str) -> Optional[TaskNode]:
        """获取任务节点"""
        return self.nodes.get(task_id)

    def get_executable_tasks(self, completed_tasks: set[str]) -> List[TaskNode]:
        """
        获取所有可执行的任务
        可执行条件：状态为PENDING，且所有依赖已完成
        """
        executable = []
        for task in self.nodes.values():
            if task.can_execute(completed_tasks):
                executable.append(task)
        return executable

    def get_completion_rate(self, completed_tasks: set[str]) -> float:
        """计算任务完成率"""
        if not self.nodes:
            return 0.0
        return len(completed_tasks) / len(self.nodes)


# 构建一个RPG任务树的示例
def build_rpg_quest_tree() -> TaskTree:
    """
    构建RPG主线任务的任务树
    模拟"拯救公主"任务
    """
    tree = TaskTree()

    # 主线任务：拯救公主
    rescue_princess = TaskNode(
        task_id="main_rescue",
        name="拯救公主",
        description="前往恶龙洞穴，击败恶龙，救出公主",
        parent_id=None
    )
    tree.add_task(rescue_princess)

    # 支线任务1：收集情报
    gather_info = TaskNode(
        task_id="side_gather_info",
        name="收集情报",
        description="向村民和旅人打听公主下落和恶龙信息",
        parent_id="main_rescue"
    )
    tree.add_task(gather_info)

    # 子任务：向村民打听
    ask_villagers = TaskNode(
        task_id="ask_villagers",
        name="向村民打听",
        description="去村庄向村民打听公主下落",
        parent_id="side_gather_info",
        dependencies=[]
    )
    tree.add_task(ask_villagers)

    # 子任务：向旅人打听
    ask_travelers = TaskNode(
        task_id="ask_travelers",
        name="向旅人打听",
        description="在旅店向旅人打听恶龙传说",
        parent_id="side_gather_info",
        dependencies=[]
    )
    tree.add_task(ask_travelers)

    # 支线任务2：提升实力
    strengthen = TaskNode(
        task_id="side_strengthen",
        name="提升实力",
        description="获取武器、防具，学习技能",
        parent_id="main_rescue"
    )
    tree.add_task(strengthen)

    # 子任务：获取武器
    get_weapon = TaskNode(
        task_id="get_weapon",
        name="获取武器",
        description="前往铁匠铺，打造一把宝剑",
        parent_id="side_strengthen",
        dependencies=[]
    )
    tree.add_task(get_weapon)

    # 子任务：获取防具
    get_armor = TaskNode(
        task_id="get_armor",
        name="获取防具",
        description="完成森林试炼，获得守护胸甲",
        parent_id="side_strengthen",
        dependencies=[]
    )
    tree.add_task(get_armor)

    # 子任务：学习技能
    learn_skill = TaskNode(
        task_id="learn_skill",
        name="学习技能",
        description="拜访魔法师，学习火焰魔法",
        parent_id="side_strengthen",
        dependencies=[]
    )
    tree.add_task(learn_skill)

    # 支线任务3：组建队伍
    build_team = TaskNode(
        task_id="side_build_team",
        name="组建队伍",
        description="招募战士、牧师、法师组成四人小队",
        parent_id="main_rescue"
    )
    tree.add_task(build_team)

    # 挑战恶龙（主线最终任务）
    challenge_dragon = TaskNode(
        task_id="challenge_dragon",
        name="挑战恶龙",
        description="进入龙穴，与恶龙战斗并救出公主",
        parent_id="main_rescue",
        dependencies=["side_gather_info", "side_strengthen", "side_build_team"]
    )
    tree.add_task(challenge_dragon)

    return tree


# 测试任务树
tree = build_rpg_quest_tree()
print("=== RPG任务树 ===")
print(f"总任务数: {len(tree.nodes)}")
print(f"根任务: {tree.get_task(tree.root_id).name}")

print("\n=== 可执行任务检查 ===")
completed = {"ask_villagers", "ask_travelers"}
executable = tree.get_executable_tasks(completed)
print(f"已完成: {completed}")
print(f"可执行任务: {[t.name for t in executable]}")

print(f"\n=== 任务完成率 ===")
print(f"当前完成率: {tree.get_completion_rate(completed)*100:.1f}%")