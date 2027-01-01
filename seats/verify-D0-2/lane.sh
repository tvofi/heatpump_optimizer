#!/bin/bash
# Run one list of harness commands in order from the finder's worktree: lane.sh <lane file>; each line is "<log name>|<command>"
cd $HOME/audit-r13-D0-s2; export PYTHONPATH=tests/hastub TMPDIR=$HOME/tmp-v O=$HOME/verify-D0-2/out PYTHONDONTWRITEBYTECODE=1
while IFS='|' read -r n c; do echo "== $n: $c"; s=$(date +%s); bash -c "$c" > "$O/$n.log" 2>&1; echo "rc=$? wall=$(( $(date +%s)-s ))s"; done < "$1"
