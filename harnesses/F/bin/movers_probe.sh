#!/bin/bash
# movers_probe.sh TREE -- drive TREE/.claude/hooks/pre-bash.sh end to end (stdin JSON) with each git MOVER
# inside a throwaway orchestrator checkout, and print the hook's exit code per subcommand.
T=$1; g=$(mktemp -d); mkdir -p "$g/state" "$g/orch"; git -C "$g/orch" init -q
printf '%s\n' "$g/orch" > "$g/state/orch-checkout"
for sub in checkout switch reset pull merge rebase stash clean restore status; do
  p=$(python3 -c 'import json,sys;print(json.dumps({"tool_name":"Bash","cwd":sys.argv[2],"tool_input":{"command":"git "+sys.argv[1]}}))' "$sub" "$g/orch")
  HPO_STATE_DIR="$g/state" bash "$T/.claude/hooks/pre-bash.sh" >/dev/null 2>&1 <<<"$p"; echo "git $sub rc=$?"
done
