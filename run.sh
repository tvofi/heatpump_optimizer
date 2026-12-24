#!/bin/bash
# Run from the root of a full checkout: run.sh <directory of this job> <python> <parallel jobs>.
# Writes <directory>/out/*.txt. "before" is the tree without the repair.
J=$(cd "$1" && pwd); P=$2; N=${3:-4}; HEAD=7877bed3510f36d2fdfdc2a8a36dd4e352bdc459; export PYTHONDONTWRITEBYTECODE=1
git fetch -q origin handoff/r12-fix-solver-tank-credit-r2; BASE=$(git rev-parse "$HEAD~2")
git worktree add -q --detach "$J/new" "$HEAD"; git worktree add -q --detach "$J/old" "$BASE"; mkdir -p "$J/out"
: > "$J/list"
for v in before as_is one_arm_cap1 exchange one_arm cap1 prev_only rounds1; do
  for h in cap55 free504 valve750 cold500; do
    if [ "$v" = before ]; then echo "old $h as_is before"; else echo "new $h $v $v"; fi >> "$J/list"
  done
done
: > "$J/list2"
for k in "two 0 6" "two 6 12" "combi 0 6" "combi 6 12"; do for t in old new; do echo "$t $k" >> "$J/list2"; done; done
xargs -P "$N" -L1 bash -c 'cd "$0/$2" && "$1" ../tkroll.py "$3" "$4" 16 > "../out/roll_$3_$5.txt" 2>&1' "$J" "$P" < "$J/list"
xargs -P "$N" -L1 bash -c 'cd "$0/$2" && "$1" ../tk.py "$3" "$4" "$5" > "../out/one_$2_$3_$4.txt" 2>&1' "$J" "$P" < "$J/list2"
for f in "$J"/out/roll_*.txt; do echo "$(basename "$f") $(grep RESULT "$f")"; done
