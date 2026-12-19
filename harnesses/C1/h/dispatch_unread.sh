#!/bin/bash
# Harness: agy_dispatch_brief.py --mode subagent on a payload citing a PROMPT.md commit the repo lacks.
# RESULT rc=<n> brief_lines=<n>  (key: exit status and whether a brief was printed for an unread PROMPT.md)
W=$(mktemp -d); git init -q "$W/r"
printf '{"name":"x","job_config":{"ccr":{"events":[{"data":{"message":{"content":"Run PROMPT.md at commit %s"}}}]}}}' 0000000000000000000000000000000000000000 > "$W/p.json"
out=$(python3 tools/audit/seat/agy_dispatch_brief.py "$W/p.json" --mode subagent --repo "$W/r" 2>&1); rc=$?
echo "$out" | tail -1 | cut -c1-120
echo "RESULT rc=$rc brief_lines=$(echo "$out" | grep -vc REFUSE)"
rm -rf "$W"
