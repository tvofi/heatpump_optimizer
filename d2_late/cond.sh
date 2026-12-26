#!/bin/bash
# bash d2_late/cond.sh HEAD40 [PYTHON]: from the repository's root, main v11.1.1 fetched. One solve at a time.
# 1. rows of cond.py on main, on the head, and on the head with the store's limit held for a circuit around the valve too.
# 2. installs 831 and 833 on both trees; each tree's plan, cut to what one pump gives, walked again on both trees' plant: hot water missed.
set -u
J=$(cd "$(dirname "$0")" && pwd); H=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "main 381da76e7e8f303993c2fafa6b79775b8ae1e422" "head $H"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
{
  "$PY" - "$J/rows.json" "$W/two.json" <<'E'
import json, sys
json.dump([r for r in json.load(open(sys.argv[1])) if r[0] == "install" and r[1].split(" ")[0] in ("831", "833", "839")], open(sys.argv[2], "w"))
E
  for t in main head; do VARIANTS=2 "$PY" -W ignore "$J/solve.py" run "$W/$t" "$W/two.json" "$W/$t.jsonl" 0/1 || exit 1; done
  for t in main head; do "$PY" -W ignore "$J/solve.py" play "$W/$t" "$W/$t.jsonl.calls" "$W/*.jsonl" "$O/play-$t.json" || exit 1; done
  "$PY" "$J/playtab.py" "$W" "$O" || exit 1
  "$PY" -W ignore "$J/cond.py" "$W/main" "$O/cond-main.jsonl" main || exit 1
  "$PY" -W ignore "$J/cond.py" "$W/head" "$O/cond-head.jsonl" head || exit 1
  "$PY" -W ignore "$J/cond.py" "$W/head" "$O/cond-all.jsonl" all || exit 1
} 2>&1 | tee "$O/cond.txt"; exit "${PIPESTATUS[0]}"
