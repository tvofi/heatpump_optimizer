#!/bin/bash
# wrap_probe.sh TREE -- pre-bash.sh exit code for `pkill x` behind each wrapper word in WRAP, end to end over stdin.
T=$1
for w in sudo doas xargs env nohup exec time command nice stdbuf setsid timeout builtin '!'; do
  p=$(python3 -c 'import json,sys;print(json.dumps({"tool_name":"Bash","tool_input":{"command":sys.argv[1]+" pkill x"}}))' "$w")
  bash "$T/.claude/hooks/pre-bash.sh" >/dev/null 2>&1 <<<"$p"; printf '%s=%s ' "$w" $?
done; echo
