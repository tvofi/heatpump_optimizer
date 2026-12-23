batch=85a2eff633efa79f7d189eba34dd99517b943d71
tree=a351f4e06de427a1b826e5f59e433c965c1023de
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=d
setup: merge-driver rc=0 seconds=1; import numpy+homeassistant rc=0 seconds=1
run.sh HPO_FAST_SHARD=4/4 rc=1 seconds=696
MODE: SCOPED -- 42 script(s) run, 2 scoped out.
SHARD: 4/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
class_ratchet.py (batch, re-run alone) rc=1 seconds=54
class_ratchet.py (plain BASE) rc=0 seconds=44

VERDICT: FAIL (part d). The only red script is tests/class_ratchet.py, on two ratchets. Neither is the known N-swallowed count of 56: the batch gives 58 vs recorded 54 (N-swallowed-failure), and P11 gives 20 vs recorded 19. The same script passes on plain BASE (BASE: N-swallowed 54, P11 flagged=23 at 23). So this is red only on the batch.
Attribution: the N-swallowed seams point at custom_components/heatpump_optimizer/{__init__,assistant_flow,config_flow,coordinator}.py. The batch changes coordinator.py (161 lines) and config_flow.py (39 lines) against BASE. The nearest merge commits are under #4859 (8eddad6) and #4854 (a1f7a189). I did not isolate which head introduced each seam, so the attribution is not confirmed.
Not verified in this part: run.sh's shard was otherwise green (the only FAILED line is class_ratchet.py). The Traceback at run.sh log line 352 is an OSError('disk full') from a test that expects it; the test reports ok right after.
Other items: no stress.py, harness_headers or drift check in this shard. #4854 stress reading is not in part d.

## FAIL lines (batch, re-run alone)
FAIL N-swallowed-failure: seams_not_carried_not_narrow_parse=58 above its recorded 54 (#3784): a new seam of the class; close it, or name why it is not one
FAIL P11: flagged=20 above its recorded 19 (#3800): a new seam of the class; close it, or name why it is not one

## last 60 lines of class_ratchet.py (batch, re-run alone)
CONTROL N-restore-race perturb --perturb lookup-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb guard-after-effect: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb tidy-lock-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-restore-race perturb --perturb note-lock-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-silent-zero null --null: seams=0 rc=0 (want 0)
CONTROL N-silent-zero perturb --plant A: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant B: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant C1: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant C2: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant D1: seams=1 rc=0 (want 1)
CONTROL N-silent-zero perturb --plant D2: seams=1 rc=0 (want 1)
CONTROL N-solve-recompute null --null: seams=0 rc=0 (want 0)
CONTROL N-solve-recompute perturb --perturb: seams=1 rc=0 (want 1)
CONTROL N-stale-step-actuation null --null: seams=0 rc=0 (want 0)
CONTROL N-stale-step-actuation perturb --perturb: seams=1 rc=0 (want 1)
CONTROL N-staleness null --null: flagged=0 rc=0 (want 0)
CONTROL N-staleness perturb --perturb: flagged=1 rc=0 (want 1)
CONTROL N-step-grid null --null --no-card: seams_total=0 rc=0 (want 0)
CONTROL N-step-grid perturb --perturb --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-step-grid perturb --perturb-dup --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-step-grid perturb --perturb-write --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-step-grid perturb --perturb-freq --no-card: seams_total=2 rc=0 (want 2)
CONTROL N-swallowed-failure null --null: seams_not_carried_not_narrow_parse=0 rc=0 (want 0)
CONTROL N-swallowed-failure perturb --perturb: seams_not_carried_not_narrow_parse=59 rc=0 (want 59)
CONTROL N-unbudgeted-background null --null: seams=0 rc=0 (want 0)
CONTROL N-unbudgeted-background perturb --perturb await-process: seams=1 rc=0 (want 1)
CONTROL N-unbudgeted-background perturb --perturb await-optimize: seams=1 rc=0 (want 1)
CONTROL N-unbudgeted-background perturb --perturb guard-elsewhere: seams=1 rc=0 (want 1)
CONTROL N-uncleared-issue null --null: seams=0 rc=0 (want 0)
CONTROL N-uncleared-issue perturb --perturb: seams=11 rc=0 (want 11)
CONTROL P1 null --null: seams_flagged=0 rc=0 (want 0)
CONTROL P1 perturb --perturb num-flag: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb bool-number: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb dyn-timedelta: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb opt-float: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb window: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb feed-instant: seams_flagged=1 rc=0 (want 1)
CONTROL P1 perturb --perturb store-leaf: seams_flagged=1 rc=0 (want 1)
CONTROL P11 null --null: flagged=0 rc=0 (want 0)
CONTROL P11 perturb --perturb direct: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb lambda: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb held-object: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb callback-parameter: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb callable-field: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb sync-field: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb alias: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb services-alias: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb dispatch-table: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb unfollowed: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb outside-callee: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb text-after-write: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb text-before-write: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb guard-elsewhere: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb guard-inverted: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb guard-namesake: flagged=1 rc=0 (want 1)
CONTROL P11 perturb --perturb second-write: flagged=1 rc=0 (want 1)
CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
CONTROL N-step-grid refuse --broken missing --no-card: rc=1 (want non-zero, 'exit status 2')
CONTROL N-step-grid refuse --broken exit --no-card: rc=1 (want non-zero, 'exit status 3')
RESULT classes=18 controls_run=15 void=2 failed=2

## last 60 lines of run.sh shard 4/4 log
  identical  setup_not_published
  identical  advisor_empty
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
      59s  python3 tests/features_surface.py
      38s  python3 tests/features_inputs.py
      44s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       0s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
       3s  python3 tests/assistant.py
     146s  python3 tests/cycle_lane.py
      56s  python3 tests/class_ratchet.py
      39s  python3 tests/validate.py
     238s  python3 tests/boost_drift_replay.py
     280s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     133s  node tests/card.mjs
       4s  node tests/card_drift.mjs 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
     695s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          did NOT run -- no changed file is in its measured closure (closure: 3 files)

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=52 output_tokens=12510 cache_creation_input_tokens=72755 cache_read_input_tokens=1693661 turns=26
METER started=2026-12-23T12:22:05Z finished=2026-12-23T12:40:36Z wall_s=1111 logs_bytes=646249 model=withheld-per-repo-rule
