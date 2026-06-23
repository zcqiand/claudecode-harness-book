# 这是教学沙盘的伪结构，真实可运行版本见代码清单 9-1
async with ClaudeSDKClient(options) as client:
    safe_checkpoint = None
    await client.query("Refactor damage formula across monster/skill/defense tables")
    async for message in client.receive_response():
        if isinstance(message, UserMessage) and message.uuid and not safe_checkpoint:
            safe_checkpoint = message.uuid

# 跑测试
if not run_tests():
    # 测试失败：原子回滚整轮
    async with ClaudeSDKClient(
        ClaudeAgentOptions(enable_file_checkpointing=True, resume=session_id)
    ) as client:
        await client.query("")
        async for message in client.receive_response():
            await client.rewind_files(safe_checkpoint)
            break