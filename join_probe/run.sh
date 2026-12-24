#!/bin/bash
# bash join_probe/run.sh BASE LEARNER BOTH [PYTHON]: the suites on three trees side by side; red lines a join adds.
# Python must be free to write its bytecode: tests/entities.py has a check that needs it.
PY=${4:-python3}; W=$(mktemp -d); J=$(cd "$(dirname "$0")" && pwd); unset PYTHONDONTWRITEBYTECODE
i=0; for r in "$1" "$2" "$3"; do i=$((i+1)); git worktree add -q --detach "$W/t$i" "$r" || exit 1; done
for f in features_surface features_cycle features_model dst_checks class_ratchet structure entities; do
  for i in 1 2 3; do (cd "$W/t$i" && PYTHONPATH=tests/hastub "$PY" "tests/$f.py" > "$W/$f.$i.txt" 2>&1; echo $? > "$W/$f.$i.rc") & done; wait
  for i in 1 2 3; do grep -aE '^ *FAIL' "$W/$f.$i.txt" | sed 's/  \[.*//' | sort > "$W/$f.$i.f"; echo "$f tree $i rc $(cat "$W/$f.$i.rc") $(grep -aE 'FAILED$|PASSED$' "$W/$f.$i.txt" | tail -1)"; [ "$(cat "$W/$f.$i.rc")" = 0 ] || [ -s "$W/$f.$i.f" ] || tail -4 "$W/$f.$i.txt"; done
  for i in 2 3; do
    echo "-- $f: red with tree $i and not on the base"; comm -13 "$W/$f.1.f" "$W/$f.$i.f" | while IFS= read -r l; do grep -aF -m1 -- "$l" "$W/$f.$i.txt" | cut -c1-900; done
    echo "-- $f: red on the base and not with tree $i"; comm -23 "$W/$f.1.f" "$W/$f.$i.f" | cut -c1-300; done
  echo "-- $f: every red line on the base"; cut -c1-160 "$W/$f.1.f"
done
echo "-- the archscore rows tests/ci_ratchet.py reads: any over its budget, per tree"
for i in 1 2 3; do (cd "$W/t$i" && "$PY" "$J/arch.py") 2>&1 | tail -3 | sed "s/^/tree $i: /"; done
