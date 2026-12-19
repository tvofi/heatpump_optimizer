#!/bin/bash
# stop_probe.sh TREE FILE -- plant a dangling citation in FILE (uncommitted), run TREE's stop-selfcheck.sh end to end, print rc, restore.
cd "$1"; cp "$2" "$2.d11orig"
printf '\nRead `tools/policy/no_such_file_d11.mjs` first.\n' >> "$2"
CLAUDE_PROJECT_DIR=$PWD bash .claude/hooks/stop-selfcheck.sh <<<'{}' 2>&1 | grep -E "AGENTS|CLAUDE|ERROR" | head -3
echo "planted $2: stop-selfcheck rc=${PIPESTATUS[0]}"
mv "$2.d11orig" "$2"
