from claude_agent_sdk import (
    ClaudeSDKClient, ClaudeAgentOptions, UserMessage, ResultMessage,
)

options = ClaudeAgentOptions(
    enable_file_checkpointing=True,            # 启用 checkpoint
    permission_mode="acceptEdits",             # 自动接受编辑
    extra_args={"replay-user-messages": None}, # 必需：让响应流包含 checkpoint UUID
)

checkpoint_id = None
session_id = None

async with ClaudeSDKClient(options) as client:
    await client.query("Refactor the authentication module")
    async for message in client.receive_response():
        # 抓取首个 user message UUID 作为恢复点
        if isinstance(message, UserMessage) and message.uuid and not checkpoint_id:
            checkpoint_id = message.uuid
        if isinstance(message, ResultMessage):
            session_id = message.session_id

# 后续 rewind：恢复 session + 空 prompt + rewind_files()
if checkpoint_id and session_id:
    async with ClaudeSDKClient(
        ClaudeAgentOptions(enable_file_checkpointing=True, resume=session_id)
    ) as client:
        await client.query("")
        async for message in client.receive_response():
            await client.rewind_files(checkpoint_id)
            break