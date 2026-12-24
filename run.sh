#!/usr/bin/env bash
# run.sh <clone> <output folder>
set -u
J=$(cd "$(dirname "$0")" && pwd); C=$(cd "$1" && pwd); mkdir -p "$2"; O=$(cd "$2" && pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
BASE=740a5e5f5e578543ec35194c3b8c7b0c1f1e7742
HEAD_SHA=5513bd872edb8454eb2a001814afd79dea814843
cd "$C" || exit 9
git fetch -q origin "$BASE" "$HEAD_SHA" || exit 9
for r in D16-k2 D17-k1 D2-k2; do git fetch -q origin "+refs/heads/r12pre/find/${r}:refs/tmp/job-${r}" || exit 9; done
for h in "$BASE" "$HEAD_SHA"; do
  s8=${h:0:8}; T="${O}/../tree-${s8}"; rm -rf "$T"; mkdir -p "$T"
  git -C "$C" archive "$h" custom_components tests dev/audit tools | tar x -C "$T"
  git -C "$C" archive refs/tmp/job-D16-k2 dev/audit/rounds/round12pre/D16/k2 | tar x -C "$T"
  git -C "$C" archive refs/tmp/job-D17-k1 dev/audit/rounds/r12pre/D17-k1 | tar x -C "$T"
  git -C "$C" archive refs/tmp/job-D2-k2 harnesses | tar x -C "$T"
  cd "$T" || exit 9
  for s in harnesses/m2_priced_bothstep.py dev/audit/rounds/round12pre/D16/k2/m3_both_legs.py dev/audit/rounds/round12pre/D16/k2/m3_resolve.py dev/audit/rounds/r12pre/D17-k1/C/away_dhw_draws.py; do
    out="${O}/${s8}-$(basename "$s" .py).txt"
    timeout 900 python3 "$s" > "$out" 2>&1; echo "rc $?" >> "$out"
  done
  timeout 3000 python3 "${J}/days.py" > "${O}/${s8}-days.txt" 2>&1; echo "rc $?" >> "${O}/${s8}-days.txt"
done
echo done > "${O}/DONE"
