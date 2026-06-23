#!/bin/bash
# post-tool-audit.sh - PostToolUse Hook审计脚本

LOG_FILE="./audit-trail.log"
TOOL_NAME="$1"
TOOL_ARGS="$2"
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

# 构建日志条目
LOG_ENTRY=$(cat <<EOF
{
  "timestamp": "$TIMESTAMP",
  "tool": "$TOOL_NAME",
  "args": "$TOOL_ARGS",
  "user": "$(whoami)",
  "session": "$CLAUDE_SESSION_ID"
}
EOF
)

# 追加到日志文件
echo "$LOG_ENTRY" >> "$LOG_FILE"

# 检查是否有违规操作
if [[ "$TOOL_ARGS" == *"rm -rf"* ]] || [[ "$TOOL_ARGS" == *"drop"* ]]; then
    echo "WARNING: Dangerous operation detected: $TOOL_NAME $TOOL_ARGS"
    exit 1
fi

exit 0