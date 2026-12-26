#!/bin/bash
# bash d2_late/cond4.sh HEAD40 [PYTHON]: (1) the four winter rows of a small direct group, both price sets, on main, on the code D2 is built on, on the same at main's
# price of warmth, and on the head; (2) a lower floor straight from the store under low limits; (3) where the slowest row's time goes.
set -u
J=$(cd "$(dirname "$0")" && pwd); H=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "main 381da76e7e8f303993c2fafa6b79775b8ae1e422" "join 4a44a6f34277cbe03b5208247b718418bf136c6e" "joinb 4a44a6f34277cbe03b5208247b718418bf136c6e" "head $H"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
"$PY" "$J/abl.py" "$W/joinb" joinb || exit 1
{ for v in 0 1; do for t in main join joinb head; do
    echo "== $t, price set $v"; PRICES=$v ONLY="winter_cold, bath" "$PY" -W ignore "$J/cond.py" "$W/$t" "$O/cond4-$t-$v.jsonl" "$t" 4 $([ $t = head ] && echo "$O/cond4-main-$v.jsonl") || exit 1
  done; done
  for t in main head; do echo "== $t, low limits"; ONLY="lower floor straight" "$PY" -W ignore "$J/cond.py" "$W/$t" "$O/cond4-low-$t.jsonl" "$t" || exit 1; done
  for t in join head; do echo "== $t, profile"; PROF=1 ONLY="shoulder, bath 0.1, behind it, limit 50" "$PY" -W ignore "$J/cond.py" "$W/$t" "$O/cond4-prof-$t.jsonl" "$t" || exit 1; done
} 2>&1 | tee "$O/cond4.txt"; exit "${PIPESTATUS[0]}"
