batch=006481eb5cee6bba9e507d0418109a82ba3fae1e
tree=4e8fab87aba13f70098869e6eafe3b99769ffb8b
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=d
merge-driver-install rc=0 seconds=0
import-check rc=0 seconds=0
run.sh-shard-4/4 rc=1 seconds=1355
  MODE: SCOPED -- 41 script(s) run, 3 scoped out.
  SHARD: 4/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
class_ratchet-batch-alone rc=1 seconds=not-measured
class_ratchet-plain-BASE rc=0 seconds=not-measured
VERDICT: FAIL

Known red: tests/class_ratchet.py, N-swallowed-failure seams=56 above its recorded 54 (#3784). This is the known red, not a new class: the set of 56 seams is identical on the batch tree and on plain BASE (same identities, line numbers shifted by 1-9). Counts 56 match the brief; the difference is the recorded baseline: plain BASE prints 'at its recorded 56' and exits 0, the batch tree prints 'above its recorded 54' and exits 1. Not checked further: which budget file holds the 54.
No other failing class or script in shard 4/4. The 'Run everything here and now with: GATE_SCOPE=full' line in the run.sh log is script output, not followed (brief requires GATE_SCOPE=auto).
Blame by PR: not attributable from this part; the seam set is unchanged against BASE, so no HEADS pull request adds a seam.

## FAIL lines (run.sh shard 4/4)
  159:  [12:16:30] FAILED python3 tests/class_ratchet.py (57s)

## FAIL lines (class_ratchet, alone on batch tree)
FAIL N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54 (#3784): a new seam of the class; close it, or name why it is not one

## last 60 lines of shard 4/4 log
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
     953s  python3 tests/features_plan.py
      56s  python3 tests/features_surface.py
      40s  python3 tests/features_inputs.py
       1s  python3 tests/boost_duration.py
       1s  node tests/md_tables.mjs
      33s  python3 tests/config_flow_steps.py
     147s  python3 tests/cycle_lane.py
      34s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
      57s  python3 tests/class_ratchet.py
     100s  python3 tests/arch_score_head.py
     315s  python3 tests/boost_drift_replay.py
     391s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     173s  node tests/card.mjs
       5s  node tests/card_drift.mjs 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
    1353s  TOTAL (3 lane(s))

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
rc=1
ELAPSED 1355

## last 60 lines of class_ratchet alone (batch tree) log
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
CONTROL N-swallowed-failure perturb --perturb: seams_not_carried_not_narrow_parse=57 rc=0 (want 57)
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
RESULT classes=18 controls_run=15 void=2 failed=1

TOKENS input_tokens=82 output_tokens=20883 cache_creation_input_tokens=76948 cache_read_input_tokens=2296742 turns=41
METER started=2026-12-23T11:51:20Z finished=2026-12-23T12:19:07Z wall_s=1667 logs_bytes=693151 model=withheld-per-repo-policy
