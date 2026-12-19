#!/bin/bash
# stop_probe2.sh TREE FILE HOOK -- plant a dangling citation in FILE (uncommitted), run HOOK (a stop-selfcheck.sh, possibly outside TREE) with CLAUDE_PROJECT_DIR=TREE; print rc; restore.
cd "$1"; cp "$2" "/tmp/claude-0/-home-user-heatpump-optimizer/82fad478-1fe8-55ca-a001-7563f177656e/scratchpad/out/F/plant.orig"
printf '\nRead `tools/policy/no_such_file_d11.mjs` first.\n' >> "$2"
echo "changed: $(git status --short | tr '\n' ' ')"
CLAUDE_PROJECT_DIR=$PWD bash "$3" <<<'{}' 2>&1 | grep -E "ERROR" | head -3
echo "planted $2 hook $3: rc=${PIPESTATUS[0]}"
cp "/tmp/claude-0/-home-user-heatpump-optimizer/82fad478-1fe8-55ca-a001-7563f177656e/scratchpad/out/F/plant.orig" "$2"; echo done
