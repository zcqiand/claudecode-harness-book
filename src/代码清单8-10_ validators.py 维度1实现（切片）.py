# 摘自 code/text-adventure-rpg/src/text_adventure_rpg/validators.py

@dataclass
class CheckReport:
    """一致性检查的结构化报告。

    把 errors / warnings 分开，是为了让调用方按严重程度路由——
    errors 触发启动失败，warnings 只打印日志。
    """

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.errors


@dataclass
class ConsistencyChecker:
    """多文件一致性检查器。"""

    data_root: Path | Traversable

    def run(self) -> CheckReport:
        """跑全部维度的检查，返回单份报告。"""
        report = CheckReport()
        scenes = self._load_directory("scenes")
        items = self._load_directory("items")
        npcs = self._load_directory("npcs")

        self._check_scene_npc_references(scenes, npcs, report)
        self._check_scene_item_references(scenes, items, report)
        self._check_scene_exit_targets(scenes, report)
        self._check_required_fields(scenes, items, npcs, report)
        return report

    def _check_scene_npc_references(
        self,
        scenes: dict[str, dict],
        npcs: dict[str, dict],
        report: CheckReport,
    ) -> None:
        """场景里引用的每个 npc_id 必须在 npcs/ 目录有对应 JSON。"""
        registered_npc_ids = set(npcs.keys())
        for scene_id, scene in scenes.items():
            for npc_id in scene.get("npcs", []):
                if npc_id not in registered_npc_ids:
                    report.errors.append(
                        f"场景 {scene_id}.json 引用了未登记的 NPC: {npc_id!r}"
                    )