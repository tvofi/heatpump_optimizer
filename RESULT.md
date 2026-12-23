batch=65a506b610c94c457aa9d5f4c0d0470b61650942
tree=52181deacf19fbc516201a6421cf000433961e6c
base=ed93672c04138000de371b57df5c5c09f228bab3
part=c
setup-import (numpy, homeassistant under tests/hastub) rc=0 seconds=unmeasured
cloud-setup-check rc=0 seconds=unmeasured
env_drift merge driver (--install-merge-driver) rc=0 seconds=unmeasured
run.sh HPO_FAST_SHARD=3/6 rc=0 seconds=2
  MODE: SCOPED -- 9 script(s) run, 35 scoped out.
  SHARD: 3/6 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
  Note: shard 3/6 ran zero scripts. tests/features.py (its only script in this shard) was scoped out: no changed file is in its measured closure (198 files). The full unscoped suite re-checks that claim on push to main.
VERDICT: PASS

No FAIL lines: every rc is 0.

Last 60 lines of run.sh log (no failures; shown for the record):

SKIP: tests/card.mjs (fast shard 6/6 runs it)

SKIP: tests/setup_qa_render.mjs (scoped out: not in the scoped run set)

SKIP: tests/card_drift.mjs (scoped out: no changed file is in its measured closure of 153 file(s))

SKIP: tests/stress.py (scoped out: no changed file is in its measured closure of 62 file(s))

SKIP: tests/harness_headers.py (fast shard 5/6 runs it)

########## wall clock ##########
       1s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 198 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 173 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 161 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 141 files)

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

NO TEST SCRIPT RAN IN SHARD 3/6: its scripts were all scoped out; the other shards report theirs.
STEP run.sh-shard-3-6 rc=0 2s

TOKENS input_tokens=22 output_tokens=8087 cache_creation_input_tokens=46877 cache_read_input_tokens=687804 turns=11
METER started=2026-12-23T17:28:59Z finished=2026-12-23T17:32:56Z wall_s=237 logs_bytes=14452 model=claude-haiku-5-5
