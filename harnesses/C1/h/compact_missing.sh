#!/bin/bash
# Harness: agy_compact_done.sh on a state dir with no corpus.txt (skips as the self-test sets them).
# RESULT rc=<n> marker_cleared=<0|1>  (key: exit status and whether compact-owed was removed)
W=$(mktemp -d); mkdir -p "$W/s/hook" "$W/p/state"; touch "$W/s/relayloop.log" "$W/p/state/compact-owed"
out=$(env HPO_STATE_DIR="$W/s" PLUGIN_ROOT="$W/p" HPO_SKIP_DAEMON_CHECK=1 HPO_SKIP_SYNC_CHECK=1 HPO_SKIP_OVERLAYS_CHECK=1 bash tools/audit/seat/agy_compact_done.sh abcdef012345 2>&1); rc=$?
echo "$out" | grep -m1 -E "REFUSED|DONE" | cut -c1-100
echo "RESULT rc=$rc marker_cleared=$([ -e "$W/p/state/compact-owed" ] && echo 0 || echo 1)"; rm -rf "$W"
