#!/bin/bash
# bash cand/judge.sh HEAD40 [PYTHON]: every published plan of refs ciproxy/d2-cand-0..3 lived in HEAD's plant, 6 s steps, then one table
set -u
J=$(cd "$(dirname "$0")" && pwd); H=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/judged"; mkdir -p "$O" "$W/tree"; RC=0
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; sha256sum "$J/cand.py"
git archive "$H" custom_components tests | tar x -C "$W/tree" || exit 1
for k in 0 1 2 3; do
  git fetch -q origin "+refs/heads/ciproxy/d2-cand-$k:refs/remotes/origin/d2-cand-$k" || exit 1
  git ls-tree -r --name-only "origin/d2-cand-$k" | grep -E "plans-.*-$k\.jsonl\.gz$" | while read -r f; do git show "origin/d2-cand-$k:$f" > "$W/$(basename "$f")"; done
  ls "$W" | grep -c -- "-$k.jsonl.gz"
done
one() { "$PY" -W ignore "$J/cand.py" judge "$W/tree" "$O/lived-$1.jsonl" "$1/32" "$W"/plans-*-$(($1 % 4)).jsonl.gz > "$O/log-$1.txt" 2>&1 || { echo "FAILED judge $1"; tail -3 "$O/log-$1.txt"; }; }
export -f one; export J PY W O
seq 0 31 | xargs -P 4 -I{} bash -c 'one {}' | tee "$O/run.txt"
grep -q FAILED "$O/run.txt" && RC=1
"$PY" "$J/cand.py" table "$O"/lived-*.jsonl | tee "$J/table-judged.txt" || RC=1
echo "judge.sh ends rc $RC"; exit $RC
