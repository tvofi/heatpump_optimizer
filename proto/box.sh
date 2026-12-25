#!/bin/bash
# box.sh <first|second|third>: every row of rows.py for one start, on a box of its own; then the rows of a low thermometer, and ten days (first only).
# box.sh <no_store|half30|half70>: every row, first start, with a rule left out or another limit. no_cold: the rows that condition 1 alone holds, first start. Run from the repository's root at the design head.
# box.sh moved_<first|second|third>: every row that moved at e021d40d, one start, and five that did not. The rule at this head only refuses more than that one, so the other rows keep their runs.
# Keeps refs/heads/handoff-wip/r12-emitter-rows10-<which> up to date; a second run goes on from there.
set -uo pipefail
which=$1; at=0.0; out=
case $which in first|moved_first) ;; second|moved_second) at=0.2;; third|moved_third) at=0.4;; no_cold) out="NO_COLD_RULE=1";; no_store) out="NO_STORE_RULE=1";; half30) out="HALF=.3";; half70) out="HALF=.7";; *) echo "BOX-FAIL which"; exit 2;; esac
ref=refs/heads/handoff-wip/r12-emitter-rows10-$which; o=$HOME/emitter-rows10; mkdir -p "$o"; head=$(git rev-parse HEAD)
export PYTHONPATH=tests/hastub:tests:custom_components:proto OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 STARTS=$at
if git fetch -q --no-write-fetch-head origin "+$ref:$ref" 2>/dev/null && [ "$(git show "$ref:head")" = "$head" ]; then
  for f in rows bias long; do git show "$ref:$f.jsonl" > "$o/$f.jsonl" 2>/dev/null || rm -f "$o/$f.jsonl"; done
fi
publish() {
  echo "$head" > "$o/head"; echo "$1" > "$o/status"
  [ -f "$o/log.txt" ] && tail -40 "$o/log.txt" | sed "s#$HOME#~#g; s#$PWD#.#g" > "$o/tail.txt"
  local idx gd tree c; idx=$(mktemp -u); gd=$(git rev-parse --absolute-git-dir)
  tree=$(cd "$o" && GIT_DIR=$gd GIT_WORK_TREE=$o GIT_INDEX_FILE=$idx sh -c 'git add -A -f -- head status $(ls rows.jsonl bias.jsonl long.jsonl tail.txt 2>/dev/null) && git write-tree') || return 1
  c=$(git -c user.name=hpo-fixer -c user.email=70032254+tvofi@users.noreply.github.com commit-tree "$tree" -m "rows, $which: $1") || return 1
  git push -q -f origin "$c:$ref" && echo "BOX $1 $ref $c $(wc -l < "$o/rows.jsonl") runs"
}
( while sleep 600; do publish running; done ) & ticker=$!
rc=0; run() { env $1 python3 proto/rows.py all "$o/$2.jsonl" ${3:-} >> "$o/log.txt" 2>&1 || rc=1; }
M="one_rad_mid_trv17 one_rad_stop measured_trv20 large_trv21_19_all measured_stop strong_above_weak_below measured measured_4way middling large_stop_warm_pipe one_rad_large_stop_warm_pipe measured_stop_warm_pipe one_rad_stop_warm_pipe one_floor_stop_warm_pipe floor_rad_strong_stop_warm_pipe large_min21_trv21_all measured_hot_water measured_heat_low measured_cold measured_100L measured_exchange small_pump floor_rad_weak measured_fire small_pump_fire measured_trv21 measured_trv21_hot_curve one_rad_trv20 measured_trv21_all measured_min19 rad_rad_weak_unanswered measured_unanswered large_lossy_top_heat_low large_lossy_floor_heat_low measured_one_thermometer measured_big_tank measured_coarse_outlet measured_4way_coarse_outlet large_trv17_21_open_valve measured_trv21_open_valve weak_trv21_19_open_valve measured_hot_valve measured_trv21_hot_valve measured_colder measured_mild_sun weak_above_strong_below strong_above_weak_below_trv21_all"
C="weak_floor_heat_low_trv21_all one_rad_mid_trv20 large_trv20_all one_rad_large_stop one_rad_mid_min21_trv21 large large_exchange large_heat_low large_cold one_floor one_rad one_rad_mid one_rad_mid_heat_low one_rad_large one_rad_large_heat_low floor_rad_strong floor_rad_strong_heat_low floor_rad_strong_stop_cold large_4way one_rad_large_4way one_rad_mid_trv21 large_trv21 one_rad_large_trv21 one_rad_mid_trv22 large_trv20 one_rad_large_trv20 one_rad_mid_heat_low_trv20 large_trv21_all large_heat_low_trv21_all large_cold_trv21_all large_trv22_all large_heat_low_trv20_all one_floor_trv21_all large_4way_trv21_all floor_rad_strong_trv21 large_min19 large_min19_trv21_all one_rad_unanswered one_rad_mid_unanswered one_rad_large_unanswered weak_floor_trv21_all weak_floor_trv21_one_thermometer large_trv21_open_valve large_hot_valve large_trv21_hot_valve one_rad_mid_low_curve"
S="large_trv21_19_all large_trv22_19_all weak_floor_heat_low_trv21_all large_trv17_21_all large_trv17_21_hot_valve large_trv21_19_flow_write large_trv19_21_flow_write large_trv17_21_flow_write weak_above_strong_below_trv21_19_all measured measured_4way measured_flow_write middling large_night measured_low_curve one_rad_mid_trv20 large_trv20_all measured_stop large_stop one_rad_large_stop large_stop_warm_pipe measured_stop_warm_pipe one_rad_stop_warm_pipe one_rad_large_stop_warm_pipe one_floor_stop_warm_pipe floor_rad_strong_stop_warm_pipe large_min21_trv21_all one_rad_mid_min21_trv21 one_floor_stop one_rad_stop floor_rad_strong_stop"
if [ "${which%%_*}" = moved ]; then run X=1 rows "$M"; publish running; elif [ "$which" = no_cold ]; then run "X=1 $out" rows "$C"; else run "X=1 $out" rows "$S"; publish running; run "X=1 $out" rows; fi
if [ "$which" = moved_first ]; then run DAYS=10 long "measured measured_min19 measured_4way middling"
elif [ -z "$out" ] && [ "${which%%_*}" != moved ]; then
  run "BIAS=-0.5" bias "one_rad_mid_trv20 large_trv20_all large_trv20 one_rad_large_trv20 one_rad_mid_trv21 large_trv21_all large_trv21_19_all large_trv19_21_all large_trv20_flow_write large_trv21_open_valve"
  [ "$which" = first ] && run "DAYS=10" long "measured measured_min19 measured_4way middling large_trv17_21_hot_valve weak_floor_heat_low_trv21_all"
fi
kill "$ticker"; grep -c FAILED "$o/log.txt"
[ $rc = 0 ] && ! grep -q FAILED "$o/log.txt" && publish done || publish "done, with failures: see tail.txt"
