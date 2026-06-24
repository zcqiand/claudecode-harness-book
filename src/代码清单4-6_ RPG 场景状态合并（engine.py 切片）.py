# 摘自 code/text-adventure-rpg/src/text_adventure_rpg/engine.py

def perceive(self) -> str:
    """环节 1：把当前环境信息整理成文本快照。

    这就是「上下文注入」的 RPG 类比：
    - 玩家 HP / 背包：全局状态，每次都注入
    - 当前场景描述 / 出口 / NPC：局部状态，按场景按需加载
    - 不在当前场景的 NPC 与物品不出现，避免噪声
    """
    lines = [
        f"== {self.current_scene.name} ==",
        self.current_scene.description,
    ]
    if self.npc_states:
        alive = [s.template.name for s in self.npc_states.values() if not s.is_dead]
        if alive:
            lines.append("你看到：" + "、".join(alive))
    if self.current_scene.items:
        items = [load_item(i).name for i in self.current_scene.items]
        lines.append("地上有：" + "、".join(items))
    lines.append("可去方向：" + "、".join(self.current_scene.exits.keys()))
    lines.append(f"[HP {self.state.player_hp}]")
    return "\n".join(lines)