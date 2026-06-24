# 摘自 code/text-adventure-rpg/src/text_adventure_rpg/persistence.py

def save_game(state: GameState, slot: str = "default", save_dir: Path | None = None) -> Path:
    """把 GameState 持久化到 <save_dir>/<slot>.json，返回最终文件路径。

    原子写入：先写 .tmp 文件，再用 os.replace 重命名。POSIX 与 Windows
    的 os.replace 都保证「文件不会处于半写状态」。
    """
    target_dir = save_dir or default_save_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{slot}.json"

    payload = state.to_dict()
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=target_dir,
        prefix=f".{slot}.",
        suffix=".tmp",
        delete=False,
    ) as tmp:
        json.dump(payload, tmp, ensure_ascii=False, indent=2)
        tmp_path = Path(tmp.name)

    os.replace(tmp_path, target)
    return target