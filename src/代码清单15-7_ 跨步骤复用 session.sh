session_id=$(claude -p "Start a security review" --bare --output-format json | jq -r '.session_id')
claude -p "Continue that review on the database layer" --bare --resume "$session_id"