#!/bin/bash
# box_trial.sh <first|second|third>: the rows of the trial and of the question for one start, on a box of its own. Run from the repository's root at the design head.
# Keeps refs/heads/handoff-wip/r12-emitter-rows3-<which> up to date with plain, trial24 and trial48 .jsonl; a second run goes on from there.
set -uo pipefail
which=$1; case $which in first) at=0.0;; second) at=0.2;; third) at=0.4;; *) echo "BOX-FAIL which"; exit 2;; esac
ref=refs/heads/handoff-wip/r12-emitter-rows3-$which; o=$HOME/emitter-trial; mkdir -p "$o"; head=$(git rev-parse HEAD)
export PYTHONPATH=tests/hastub:tests:custom_components:proto OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 STARTS=$at
if git fetch -q --no-write-fetch-head origin "+$ref:$ref" 2>/dev/null && [ "$(git show "$ref:head")" = "$head" ]; then
  for f in plain trial24 trial48; do git show "$ref:$f.jsonl" > "$o/$f.jsonl" 2>/dev/null || rm -f "$o/$f.jsonl"; done
fi
publish() {
  echo "$head" > "$o/head"; echo "$1" > "$o/status"
  [ -f "$o/log.txt" ] && tail -40 "$o/log.txt" | sed "s#$HOME#~#g; s#$PWD#.#g" > "$o/tail.txt"
  local idx gd tree c; idx=$(mktemp -u); gd=$(git rev-parse --absolute-git-dir)
  tree=$(cd "$o" && GIT_DIR=$gd GIT_WORK_TREE=$o GIT_INDEX_FILE=$idx sh -c 'git add -A -f -- head status $(ls plain.jsonl trial24.jsonl trial48.jsonl tail.txt 2>/dev/null) && git write-tree') || return 1
  c=$(git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com commit-tree "$tree" -m "rows, $which start: $1") || return 1
  git push -q -f origin "$c:$ref" && echo "BOX $1 $ref $c $(wc -l < "$o/plain.jsonl") runs"
}
( while sleep 600; do publish running; done ) & ticker=$!
rc=0
# the rows a cool floor and a trial can change: without a trial, then with one of 24 and one of 48 hours
S="weak_above_strong_below_trv21_19_all large_trv17_21_all large_trv21_17_all measured_trv21_17_all one_rad_mid_trv17 one_floor_trv17_all measured measured_trv21_all measured_min19 measured_cold middling weak_above_strong_below strong_above_weak_below large_trv21_19_all large_trv22_19_all large_trv19_21_all measured_trv19_21_all strong_above_weak_below_trv19_21_all large_trv17_21_mild_sun large_trv17_21_sun large_trv17_21_stove large_trv17_21_colder weak_above_strong_below_trv21_19_mild_sun measured_mild_sun measured_colder"
python3 proto/rows.py all "$o/plain.jsonl" $S large_trv17_21_said large_trv19_21_said measured_trv21_17_said weak_above_strong_below_trv21_19_said strong_above_weak_below_trv19_21_said >> "$o/log.txt" 2>&1 || rc=1
for h in 24 48; do grep '"today"' "$o/plain.jsonl" > "$o/trial$h.new"; cat "$o/trial$h.jsonl" 2>/dev/null | grep -v '"today"' >> "$o/trial$h.new"; mv "$o/trial$h.new" "$o/trial$h.jsonl"
  TRIAL=$h python3 proto/rows.py all "$o/trial$h.jsonl" $S >> "$o/log.txt" 2>&1 || rc=1; done
kill "$ticker"; grep -c FAILED "$o/log.txt"
[ $rc = 0 ] && ! grep -q FAILED "$o/log.txt" && publish done || publish "done, with failures: see tail.txt"
