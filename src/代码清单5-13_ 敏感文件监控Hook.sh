#!/bin/bash
# sensitive-file-monitor.sh - 监控敏感文件访问

SENSITIVE_PATTERNS=(
    ".env"
    "*.pem"
    "*.key"
    "id_rsa"
    "id_ed25519"
    "credentials.json"
)

TOOL_ARGS="$2"

for pattern in "${SENSITIVE_PATTERNS[@]}"; do
    if [[ "$TOOL_ARGS" == *"$pattern"* ]]; then
        echo "ALERT: Access to sensitive file pattern '$pattern' detected"
        echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") - SENSITIVE_ACCESS - $TOOL_ARGS" >> ./security-alert.log
    fi
done