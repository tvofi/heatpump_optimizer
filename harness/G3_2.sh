#!/bin/bash
# G3_2: merge_pr.sh's live-head refusal (`HEAD MOVED`, merge_pr.sh:519) is outside its own --self-test.
# Run from a worktree root at the baseline. MODE=null: no edit. MODE=mutant: the guard made a no-op.
# MODE=control: the stage refusal at :554 made a no-op instead (shows the self-test can go red).
set -u
MODE=${MODE:-mutant}; root=$(pwd)
W=$(mktemp -d); git worktree add -q --detach "$W/t" HEAD >/dev/null 2>&1 || exit 2; cd "$W/t"
python3 - "$MODE" <<'PY'
import pathlib,sys
m=sys.argv[1]; p=pathlib.Path("tools/audit/seat/merge_pr.sh"); s=p.read_text()
o={"mutant":'[ "$live" = "$S" ] || { echo "HEAD MOVED: $live"; exit 1; }',
   "control":'[ "$crc" = 0 ] || { echo "NOT READY: $cls"; exit 1; }'}.get(m)
if o: assert s.count(o)==1; p.write_text(s.replace(o,"true || "+o.split(" || ",1)[1]))
PY
bash tools/audit/seat/merge_pr.sh --self-test >"$W/out" 2>&1; rc=$?
echo "RESULT mode=$MODE merge_pr_selftest_rc=$rc $(grep -E '^merge_pr self-test' "$W/out")"
cd "$root"; git worktree remove --force "$W/t" >/dev/null 2>&1; rm -rf "$W"
