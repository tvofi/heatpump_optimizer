#!/usr/bin/env bash
# dl_all.sh <repo> <sha40> <outdir> <half 0|1>: the plants of plants.txt (61 moved ones, most important first), from r10_deeplink_mutants.py at one commit, four at a time,
# each worker on its own copy of the tree; FAIL names whole.
set -u
K=${WORKERS:-4}; I=$(seq 0 $((K - 1))); PL=${PLANTS:-}
R=$1; S=$2; O=$3; half=$4; H=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$O"; O=$(cd "$O" && pwd)
D=tools/audit/seat/r10_deeplink_mutants.py
for i in $I; do git -C "$R" worktree add -q --detach "$W/$i" "$S"; done
# card.mjs reads a payload whose name is made from the tree's own path, so each tree writes its own
for i in $I; do (cd "$W/$i" && PYTHONPATH=tests/hastub python3 tests/plan_view.py > "$O/plan_view$i.txt" 2>&1; echo "plan_view $i rc $?") & done; wait
(cd "$W/0" && node --max-old-space-size=4096 tests/card.mjs > "$O/clean.txt" 2>&1; echo $? > "$O/clean.rc"); echo "clean card rc $(cat "$O/clean.rc")"
n=$(grep -c '^  ok' "$O/clean.txt"); echo "clean card checks $n"
if [ "$(cat "$O/clean.rc")" != 0 ] || [ "$n" -lt 2000 ] || ! grep -q '^ALL CARD CHECKS PASSED' "$O/clean.txt" || grep -q '^  FAIL' "$O/clean.txt"; then
  tail -30 "$O/clean.txt"; echo "SETUP-REFUSED: the unmutated card test is not green here with its checks, nothing was run"; exit 3; fi
python3 -B "$W/0/$D" --self-test 2>&1 | tail -5 | tee "$O/self-test.txt"
python3 -B - "$W/0/$D" "$O" "$H/plants.txt" "$half" "$K" "$PL" <<'E'
import importlib.util, sys
s = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
n = open(sys.argv[3]).read().split()
assert set(n) <= set(m.PLANTS)
n = sys.argv[6].split() or n[int(sys.argv[4])::2]
k = int(sys.argv[5])
for i in range(k): open(f"{sys.argv[2]}/names{i}.txt", "w").write("\n".join(n[i::k]) + "\n")
print("plants", len(n), "expected green", len(m.GREEN) if hasattr(m, "GREEN") else "?")
E
for i in $I; do (cd "$W/$i" && python3 -B "$H/dl_run.py" "$W/$i/$D" "$W/$i" "$O/kills$i.jsonl" $(cat "$O/names$i.txt") > "$O/run$i.txt" 2>&1; echo "worker $i rc $?") & done; wait
cat "$O"/kills?.jsonl > "$O/kills.jsonl"; echo "recorded $(wc -l < "$O/kills.jsonl")"
grep -h '"tail": \["' "$O/kills.jsonl" | cut -c1-200 | sed 's/^/NO KILL, red without a failing check: /'
for i in $I; do git -C "$R" worktree remove --force "$W/$i"; done
