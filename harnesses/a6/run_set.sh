#!/usr/bin/env bash
# Run a set of test scripts from the repo root (cwd), 4 at a time; print per-script exit, ok-count and last line.
# usage: run_set.sh LABEL script1 script2 ...
label=$1; shift
export PYTHONPATH="$PWD/tests/hastub" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOLDEN_MODE=strict
out=${RUNSET_OUT:-/tmp/runset}/$label; mkdir -p "$out"
printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'f={}; n=$(basename $f .py); timeout 5400 python3 $f > '"$out"'/$n.log 2>&1; echo $? > '"$out"'/$n.rc'
for f in "$@"; do n=$(basename $f .py); printf '%-28s rc=%s ok=%-5s fail=%-3s | %s\n' "$n" "$(cat $out/$n.rc)" "$(grep -c '^ *ok ' $out/$n.log)" "$(grep -ci '^ *\(FAIL\|not ok\)' $out/$n.log)" "$(grep -v '^\s*$' $out/$n.log | tail -1 | cut -c1-110)"; done
