gh pr diff "$1" | claude -p \
  --bare \
  --append-system-prompt "You are a security engineer. Review for vulnerabilities." \
  --output-format json