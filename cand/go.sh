#!/bin/bash
# bash cand/go.sh K/N [PYTHON]: every N-th house from the K-th, two draws of the prices, in six trees; then every plan walked in one plant in 6 s steps
set -u
J=$(cd "$(dirname "$0")" && pwd); K=$1; k=${K%/*}; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; RC=0
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; grep -m1 'model name' /proc/cpuinfo; nproc
T="candidate:270a5ff064f180664d48b41365ca7895a426ceb7 v11.2.0:ab7f45c2ad693af71ac60614e56cfc76a5e91581 ca2af75a:ca2af75a9dacc7068d1746f81383be35eba31db9 ca2af75a+repair:e011c77b1e9962d9863e5f5213a09b49559f4af8 87b3510e:87b3510eb6927ec748bb46a817869c41e98189b0 batchD:24cfe160e6850aa6213e76ff8e1c03743f873e92"
for t in $T; do mkdir "$W/${t%%:*}"; git archive "${t##*:}" custom_components tests | tar x -C "$W/${t%%:*}" || exit 1; done
one() { "$PY" -W ignore "$J/cand.py" solve "$W/$1" "$1" "$O/plans-$1-$k.jsonl" "$K" 2 > "$O/log-$1-$k.txt" 2>&1 || { echo "FAILED solve $1"; tail -3 "$O/log-$1-$k.txt"; }
  "$PY" -W ignore "$J/cand.py" judge "$W/candidate" "$O/plans-$1-$k.jsonl" "$O/lived-$1-$k.jsonl" "$K" >> "$O/log-$1-$k.txt" 2>&1 || { echo "FAILED judge $1"; tail -3 "$O/log-$1-$k.txt"; }; echo "$1 done $(date -u +%H:%M)"; }
export -f one; export J K k PY W O
printf '%s\n' $T | sed 's/:.*//' | xargs -P 4 -I{} bash -c 'one {}' | tee "$O/run-$k.txt"
grep -q FAILED "$O/run-$k.txt" && RC=1
"$PY" "$J/cand.py" table "$O"/lived-*-$k.jsonl | tee "$J/table-$k.txt" || RC=1
gzip -f "$O"/plans-*-$k.jsonl
echo "go.sh $K ends rc $RC"; exit $RC
