# 摘自 code/text-adventure-rpg/src/text_adventure_rpg/__main__.py

consistency = run_consistency_check()
if not consistency.passed:
    print(format_report(consistency))
    print("\n启动失败：数据契约不一致。请修复 errors 后再运行。")
    return 2
if consistency.warnings:
    print(format_report(consistency))