head=a6a0a90d2398abd0a46930b789c4ddd263dbe36f
target=HEAD
main=e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
merged-tree=64e5d7e04196507385e36b906b2575a88d6e126d
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=1 137 steps replayed (FULL selection); policy-lint-mutants rc=1 on the shallow clone, rc=0 on the unshallowed clone; all other steps rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL (run.sh: class_ratchet.py FAIL N-swallowed-failure 56 above recorded 54; stress.py FAIL 1 of 133, CPU budget 394x vs 387x; both reproduced on the unshallowed clone)

## run.sh log tail (rc=1)
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
       4s  python3 tests/closure.py selftest
    1897s  python3 tests/features.py
    1121s  python3 tests/features_plan.py
      89s  python3 tests/features_surface.py
      47s  python3 tests/features_inputs.py
      42s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1686s  python3 tests/entities.py
      19s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     322s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      50s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
     212s  python3 tests/cycle_lane.py
      42s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      13s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     165s  python3 tests/finite_boundary.py
      80s  python3 tests/class_ratchet.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     615s  python3 tests/env_drift.py --all e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
    2501s  python3 tests/arch_score.py
      98s  python3 tests/arch_score_head.py
      46s  python3 tests/validate.py
     126s  python3 tests/edge.py
     136s  python3 tests/backtest.py
     455s  python3 tests/boost_drift_replay.py
     523s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
      15s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
      10s  node tests/card_drift.mjs e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea
     888s  python3 tests/stress.py
     179s  python3 tests/harness_headers.py
    6923s  TOTAL (3 lane(s))

3 TEST SCRIPT(S) FAILED

## replay policy-lint-mutants log (rc=1 on shallow clone; rc=0 on rerun, log in rerun/)
MUTANTS: the entry point exited 1 on the corpus as it stands. The null control above passed in-process, so this lane does not believe the tree is red; an entry that refuses a healthy corpus fails every arm below for free. First refusal: (refused with no FIXTURE line)

## class_ratchet rerun tail (rc=1)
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

## stress alone rerun tail (rc=1)
  winter_extreme/1z/dhw              RSS peak   126.2 MiB, attributable   0.4 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   126.2 MiB, attributable   0.4 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   126.2 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   126.2 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   126.2 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   126.2 MiB, attributable   0.4 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   126.2 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   126.2 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39509 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): -16.8 B/solve over 60 solves; 2051.4 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.4 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 140.9 s of solver CPU against 2.1 s of reference CPU = 65.80x; budget is 68.54x
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.98x (352x x 1.1 wobble), sweep budget 1.04x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

1 of 133 STRESS CHECKS FAILED

TOKENS input_tokens=334 output_tokens=74557 cache_creation_input_tokens=276594 cache_read_input_tokens=18286383 turns=167
METER started=2026-12-23T13:35:07Z finished=2026-12-23T16:36:06Z wall_s=10859 logs_bytes=3338603 model=claude-haiku-5-5
