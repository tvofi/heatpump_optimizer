#!/bin/bash
# bash join_probe/run.sh BASE LEARNER CYCLE [PYTHON]: tests/entities.py and tests/features_surface.py on three trees side by side; red lines a join adds
PY=${4:-python3}; W=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
i=0; for r in "$1" "$2" "$3"; do i=$((i+1)); git worktree add -q --detach "$W/t$i" "$r" || exit 1; done
for f in entities features_surface; do
  for i in 1 2 3; do (cd "$W/t$i" && PYTHONPATH=tests/hastub "$PY" "tests/$f.py" > "$W/$f.$i.txt" 2>&1; echo $? > "$W/$f.$i.rc") & done; wait
  for i in 1 2 3; do grep -E '^ *FAIL' "$W/$f.$i.txt" | sed 's/  \[.*//' | sort > "$W/$f.$i.f"; echo "$f tree $i rc $(cat "$W/$f.$i.rc") $(grep -E 'FAILED$|PASSED$' "$W/$f.$i.txt" | tail -1)"; done
  for i in 2 3; do
    echo "== $f: red with tree $i and not on the base"; comm -13 "$W/$f.1.f" "$W/$f.$i.f" | while IFS= read -r l; do grep -F -m1 -- "$l" "$W/$f.$i.txt" | cut -c1-900; done
    echo "== $f: red on the base and not with tree $i"; comm -23 "$W/$f.1.f" "$W/$f.$i.f" | cut -c1-300; done
  echo "== $f: every red line on the base"; cut -c1-160 "$W/$f.1.f"
done
