#!/bin/bash
# box.sh <first|second|third>: every row of rows.py for one start, on a box of its own. Run from the repository's root at the design head.
# Keeps refs/heads/handoff-wip/r12-emitter-rows2-<which> up to date with rows, bias, long and one .jsonl; a second run goes on from there.
# rows.py `all` books today's run for a row that never moved, so no old number is trusted: everything is run again.
set -uo pipefail
which=$1; case $which in first) at=0.0;; second) at=0.2;; third) at=0.4;; *) echo "BOX-FAIL which"; exit 2;; esac
ref=refs/heads/handoff-wip/r12-emitter-rows2-$which; o=$HOME/emitter-rows; mkdir -p "$o"; head=$(git rev-parse HEAD)
export PYTHONPATH=tests/hastub:tests:custom_components:proto OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 STARTS=$at
if git fetch -q --no-write-fetch-head origin "+$ref:$ref" 2>/dev/null && [ "$(git show "$ref:head")" = "$head" ]; then
  for f in rows bias long one; do git show "$ref:$f.jsonl" > "$o/$f.jsonl" 2>/dev/null || rm -f "$o/$f.jsonl"; done
fi
publish() {
  echo "$head" > "$o/head"; echo "$1" > "$o/status"
  [ -f "$o/log.txt" ] && tail -40 "$o/log.txt" | sed "s#$HOME#~#g; s#$PWD#.#g" > "$o/tail.txt"
  local idx gd tree c; idx=$(mktemp -u); gd=$(git rev-parse --absolute-git-dir)
  tree=$(cd "$o" && GIT_DIR=$gd GIT_WORK_TREE=$o GIT_INDEX_FILE=$idx sh -c 'git add -A -f -- head status $(ls rows.jsonl bias.jsonl long.jsonl one.jsonl tail.txt 2>/dev/null) && git write-tree') || return 1
  c=$(git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com commit-tree "$tree" -m "rows, $which start: $1") || return 1
  git push -q -f origin "$c:$ref" && echo "BOX $1 $ref $c $(wc -l < "$o/rows.jsonl") runs"
}
( while sleep 600; do publish running; done ) & ticker=$!
rc=0
python3 proto/rows.py all "$o/rows.jsonl" >> "$o/log.txt" 2>&1 || rc=1
# a thermometer that reads 0.5 K low, the rows of the second decision
BIAS=-0.5 python3 proto/rows.py all "$o/bias.jsonl" one_rad_mid_trv20 large_trv20_all large_trv20 one_rad_large_trv20 one_rad_mid_trv21 large_trv21_all large_trv21_19_all large_trv19_21_all >> "$o/log.txt" 2>&1 || rc=1
# ten days: when the measured house reaches its last position, and whether a split house stays put
[ "$which" = first ] && { DAYS=10 python3 proto/rows.py all "$o/long.jsonl" measured measured_min19 measured_heat_low middling large_trv21_19_all weak_floor_heat_low_trv21_all >> "$o/log.txt" 2>&1 || rc=1; }
# what a position per circuit does: the same rows with one position for both
S="measured measured_flow_write middling strong_above_weak_below weak_above_strong_below weak_above_strong_below_trv21_19_all weak_above_strong_below_trv21_all weak_above_strong_below_low_curve strong_above_weak_below_trv21_all large_trv17_21_all large_trv19_21_all"
ONE_POSITION=1 python3 proto/rows.py all "$o/one.jsonl" $S >> "$o/log.txt" 2>&1 || rc=1
kill "$ticker"; grep -c FAILED "$o/log.txt"
[ $rc = 0 ] && ! grep -q FAILED "$o/log.txt" && publish done || publish "done, with failures: see tail.txt"
