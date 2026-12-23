batch=e8b3a1104bdb6706290005d36cb725b74a6752c2
tree=513c3fb340c7fd71ab97198a1f3133f15169a9ab
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=d
setup: cloud-setup --check rc=0 seconds=0
import-check: PYTHONPATH=tests/hastub numpy,homeassistant rc=0 seconds=0
run.sh (HPO_FAST_SHARD=4/4) rc=1 seconds=1187
  MODE: SCOPED -- 41 script(s) run, 3 scoped out.
SHARD: 4/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
class_ratchet.py (batch, alone) rc=1 seconds=67
class_ratchet.py (plain BASE, alone) rc=0 seconds=55

VERDICT: FAIL

FAIL lines (shard 4/4, tests/class_ratchet.py):
FAIL N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54 (#3784): a new seam of the class; close it, or name why it is not one
Cause: the batch tree records seams_not_carried_not_narrow_parse at 54 (dev/audit/config/class_ratchet.json, N-swallowed-failure, #3784); the code holds 56 seams, the same count as plain BASE, which records 56. The 54 comes from commit a9bcae40 (R12-INSTR-CLASS-BARRIERS), an ancestor of all three heads (#4851, #4852, #4808), so it is not one pull request's file: no single head drops out on this evidence.

Last 60 lines of the shard log:
  identical  layout_editing_dragged
  identical  layout_editing_tidy
  identical  picker_open_filtered
  identical  wood_alert
  identical  wood_lane
  identical  wood_whatif
  identical  away_toggle
  identical  away_return
  identical  away_status
  identical  boost_off
  identical  boost_running
  identical  boost_expiring
  identical  boost_no_dhw
  identical  boost_running_sv
  identical  editor_schema
  identical  history_panned
  identical  history_deep_panned
  identical  history_no_power
  identical  history_unavailable
  identical  history_pending

card_drift: identical in all 50 states

SKIP: tests/stress.py (fast shard 1/4 runs it)

SKIP: tests/harness_headers.py (fast shard 3/4 runs it)

########## wall clock ##########
       5s  python3 tests/closure.py selftest
     772s  python3 tests/features_plan.py
      67s  python3 tests/features_surface.py
      41s  python3 tests/features_inputs.py
       0s  python3 tests/boost_duration.py
       1s  node tests/md_tables.mjs
      35s  python3 tests/config_flow_steps.py
     150s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      20s  python3 tests/typing_ruler.py
      63s  python3 tests/class_ratchet.py
      67s  python3 tests/arch_score_head.py
     236s  python3 tests/boost_drift_replay.py
     258s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     170s  node tests/card.mjs
       5s  node tests/card_drift.mjs 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
    1185s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          did NOT run -- no changed file is in its measured closure (closure: 3 files)

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED


TOKENS input_tokens=118 output_tokens=27225 cache_creation_input_tokens=110277 cache_read_input_tokens=3296427 turns=59
METER started=2026-12-23T11:06:44Z finished=2026-12-23T11:34:18Z wall_s=1654 logs_bytes=689207 model=claude-haiku-5-5
