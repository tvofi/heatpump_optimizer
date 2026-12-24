#!/bin/bash
# bash multirun_probe/run.sh <40-hex sha>...: the replay on each commit, then each against the first.
# Results: multirun_probe/out/<first 8>.json and out/compare.txt
export PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1; PY=${PY:-python3}
P=$(cd "$(dirname "$0")" && pwd); ROOT=$(git -C "$P" rev-parse --show-toplevel); mkdir -p "$P/out"
first=${1:0:8}
for sha in "$@"; do
  s=${sha:0:8}; t=$SECONDS
  git -C "$ROOT" cat-file -e "$sha^{commit}" 2>/dev/null || git -C "$ROOT" fetch -q origin "$sha" || { echo "$s: not found"; exit 1; }
  D=$(mktemp -d); git -C "$ROOT" archive "$sha" custom_components tests | tar x -C "$D"
  (cd "$D" && "$PY" "$P/multi.py" "$P/h" "$P/out/$s.json" "$(nproc)") || { echo "$s: the replay failed"; exit 1; }
  rm -rf "$D"; echo "$s: replayed in $((SECONDS - t)) s"
  [ "$s" = "$first" ] || { echo "== $s against $first"; "$PY" "$P/judge.py" "$P/out/$first.json" "$P/out/$s.json"; } | tee -a "$P/out/compare.txt"
done
