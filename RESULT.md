batch=38254fadb1cfc14da9dd3b00fc62ad82db3f94e8
tree=c830f7cbb98a6a8c45acbdbe4dd94c551e5b7286
base=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
part=d
run.sh-4/4 rc=1 seconds=2249
class_ratchet-batch rc=1 seconds=91
class_ratchet-BASE rc=0 seconds=78
VERDICT: FAIL

Red only on the batch: tests/class_ratchet.py, check N-swallowed-failure (seams_not_carried_not_narrow_parse=56, recorded 54, #3784). Green on BASE (rc=0). The new uncarried seams come from six log-level downgrades (warning/error/info to debug) in custom_components/heatpump_optimizer (coordinator.py, issues.py, services.py, button.py), all in batch-tree commit 42bcd739fee90d5decb370bcdaaf37a7865fc2dd. That commit's subject cites #4453 #4466 #4467 #4468 #4470 #4476 #4694, none of which is in HEADS, so I cannot name a HEADS pull request for it; the batch-only red is attributed to that commit, not to a listed head.

FAIL lines (run.sh shard 4/4):
  [10:56:32] FAILED python3 tests/class_ratchet.py (157s)
FAIL N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54 (#3784): a new seam of the class; close it, or name why it is not one

FAIL lines (class_ratchet, batch):
FAIL N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54 (#3784): a new seam of the class; close it, or name why it is not one

Last 60 lines of run.sh shard 4/4 log:
  identical  setup_single_buffer
  identical  setup_two_tank
  identical  setup_coil
  identical  advisor_page
  identical  savings_page
  identical  savings_empty
  identical  health_page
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
    1386s  python3 tests/features_plan.py
     101s  python3 tests/features_surface.py
      54s  python3 tests/features_inputs.py
       1s  python3 tests/boost_duration.py
       0s  node tests/md_tables.mjs
      43s  python3 tests/config_flow_steps.py
     216s  python3 tests/cycle_lane.py
      56s  python3 tests/structure.py
      34s  python3 tests/typing_ruler.py
     157s  python3 tests/class_ratchet.py
    2137s  python3 tests/arch_score.py
     111s  python3 tests/arch_score_head.py
     479s  python3 tests/boost_drift_replay.py
     499s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     221s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
      10s  node tests/card_drift.mjs 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
    2248s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
STEP run.sh-4/4 rc=1 2249s

Last 60 lines of class_ratchet batch log:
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
rc=1 91s

TOKENS input_tokens=106 output_tokens=24111 cache_creation_input_tokens=100856 cache_read_input_tokens=2884152 turns=53
METER started=2026-12-23T10:19:57Z finished=2026-12-23T11:06:00Z wall_s=2763 logs_bytes=712237 model=claude-haiku-5-5
