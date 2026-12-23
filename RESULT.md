head=b779d7ff06125550829c748155dcf24762bde539
target=HEAD
main=0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
merged-tree=f9ec107caf7912de26a979b2057513a5ebbeb015
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 6 scoped out.
selftests rc=1 scripts run (84): launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push merge-main-bot figure-block dependency-graph-census app-verdict-poster budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants app-approval verdict-bus
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Notes (the seat changed nothing in the pull request; these are the failing checks):
- run.sh: 1 TEST SCRIPT(S) FAILED, the only one tests/stress.py (first run, alone on the box, 16:29:45-16:46:55, FAILED after 1030s). The first run's own FAIL lines were not captured in run.sh.log, only the FAILED summary line.
- stress re-run ALONE under gate_lock take (label ciproxy), after every other check had finished: rc=1, '1 of 133 STRESS CHECKS FAILED'. Failing check: 'the sweep as a whole costs what it has always cost, relative to this machine' [138.9 s of solver CPU vs 1.9 s of reference CPU = 71.38x, over the 68.54x budget] (stress-alone.log:196).
- selftests: 1 step(s) rc!=0: self-tests-outside-seat. self-tests-outside-seat: 'SELF-TEST FAILED' with 'every module with a log_held site in d16-writes is in HOLD_MODULES: got [\'price_model\'], want []' (st-self-tests-outside-seat.log). Also FAIL lines for D1 and D2 in that log.
- harness_headers.py passed inside run.sh (no sysid_estimator_frontier time-bound claim was needed).
- app-approval and verdict-bus self-tests ran after run.sh finished: rc=0 both.

Last 60 lines of each nonzero log:

--- run.sh.log (rc=1)

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
       5s  python3 tests/closure.py selftest
    2148s  python3 tests/features.py
    1340s  python3 tests/features_plan.py
      88s  python3 tests/features_surface.py
      58s  python3 tests/features_inputs.py
      47s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       2s  python3 tests/features_dhw.py
    1724s  python3 tests/entities.py
      23s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     384s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      55s  python3 tests/config_flow_steps.py
       5s  python3 tests/assistant.py
     244s  python3 tests/cycle_lane.py
      42s  python3 tests/structure.py
      29s  python3 tests/typing_ruler.py
      13s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      16s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     169s  python3 tests/finite_boundary.py
      98s  python3 tests/class_ratchet.py
       9s  python3 tests/layout.py
       5s  python3 tests/deployment_shape.py
     777s  python3 tests/env_drift.py --all 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
      98s  python3 tests/arch_score_head.py
     103s  python3 tests/validate.py
     180s  python3 tests/edge.py
     205s  python3 tests/backtest.py
     441s  python3 tests/boost_drift_replay.py
     515s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     307s  node tests/card.mjs
      12s  node tests/card_drift.mjs 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
    1030s  python3 tests/stress.py
     225s  python3 tests/harness_headers.py
    7772s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

--- st-self-tests-outside-seat.log (selftests rc=1)
ok D7 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4969loc, s2:6f/4969loc, s3:6f/4969loc]
ok D9 mode=cells seats=3 universe=130 [s1:130f/117935loc, s2:130f/117935loc, s3:130f/117935loc]
ok D10 mode=cells seats=3 universe=151 [s1:151f/117935loc, s2:151f/117935loc, s3:151f/117935loc]
ok D11 mode=cells seats=3 universe=1774 [s1:1774f/0loc, s2:1774f/0loc, s3:1774f/0loc]
ok D12 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
ok D17 mode=cells seats=3 universe=136 [s1:136f/94501loc, s2:136f/94501loc, s3:136f/94501loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
ok D0 mode=cells seats=3 universe=3 [s1:3f/22837loc, s2:3f/22837loc, s3:3f/22837loc]
ok D1 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
FAIL D2 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/arbiter_record.py', 'M3', None)
ok D3 mode=cells seats=3 universe=217 [s1:12f/32382loc, s2:18f/18875loc, s3:187f/66678loc]
ok D4 mode=cells seats=3 universe=18 [s1:18f/27831loc, s2:18f/27831loc, s3:18f/27831loc]
ok D5 mode=cells seats=10 universe=1127 [s1:17f/0loc/0u, s2:622f/0loc/0u, s3:64f/46956loc/0u, s4:66f/70979loc/0u, s5:92f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:34f/0loc/0u, s9:69f/0loc/0u, s10:64f/0loc/0u]
ok D6 mode=files seats=11 universe=430 [s1:13f/0loc/0u, s2:70f/0loc/0u, s3:1f/0loc/0u, s4:1f/23434loc/0u, s5:166f/0loc/0u, s6:96f/67414loc/0u, s7:43f/0loc/0u, s8:2f/0loc/0u, s9:2f/0loc/0u, s10:1f/0loc/0u, s11:35f/27087loc/0u]
ok D7 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4969loc, s2:6f/4969loc, s3:6f/4969loc]
ok D9 mode=cells seats=3 universe=130 [s1:130f/117935loc, s2:130f/117935loc, s3:130f/117935loc]
ok D10 mode=cells seats=3 universe=151 [s1:151f/117935loc, s2:151f/117935loc, s3:151f/117935loc]
ok D11 mode=cells seats=3 universe=1774 [s1:1774f/0loc, s2:1774f/0loc, s3:1774f/0loc]
ok D12 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=129 [s1:129f/94501loc, s2:129f/94501loc, s3:129f/94501loc]
ok D17 mode=cells seats=3 universe=136 [s1:136f/94501loc, s2:136f/94501loc, s3:136f/94501loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
   D16 and D17 arms: 5/5 held
   coverage arm drop D10's universe: refused=True names ['custom_components/heatpump_optimizer/py.typed']=True
   coverage arm strip tests/ and blueprints/ globs: refused=True names ['tests/closure.py', 'blueprints/automation/notifications.yaml']=True
   coverage arms dead/unreasoned exclusion: refused=True/True
   coverage arm exclude a covered path: refused=True; null control custom_components/heatpump_optimizer/optimizer.py covered=True
   harness-citation arms: True, null True
   harness-citation arm over 19 briefs: True
   ledger arms: live True, cap refused True, line refused True/True/True/True; D5 at its cap True, one under refuses s7 True
   D5 comment-line arms: plant measured True, outside refused True, D6 null refused True, no line refused True, narrow refused True, unstatic refused True
   default verdict: live True, no D10 refused True, uncited refused True
   default invocation: live rc=0, blueprints dropped rc=1
   yardstick records: covered=True, refused without the exclusion=True
   evaluation arms: 68/68 held; --round 1 rc=1; --open-cards rc=2, marked rc=0, unmarked rc=1 ['UNMARKED C2', 'UNMARKED C3']
   population arms: 28/28 held
SELF-TEST passed (every perturbed scope refused)
leaving out d12-installs: tests/doc_claims.py runs its arms
SELF-TEST passed (167 arms)
SELF-TEST FAILED
  every module with a log_held site in d16-writes is in HOLD_MODULES: got ['price_model'], want []

--- stress-alone.log (rc=1)
  winter_extreme/1z/dhw              RSS peak   126.6 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   126.6 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   126.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   126.6 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   126.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   126.6 MiB, attributable   0.5 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   126.6 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   126.6 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39482 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 55.1 B/solve over 60 solves; 2125.9 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.6 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 138.9 s of solver CPU against 1.9 s of reference CPU = 71.38x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [138.9 s of solver CPU vs 1.9 s of reference CPU = 71.38x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.35x (352x x 1.1 wobble), sweep budget 0.96x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

TOKENS input_tokens=422 output_tokens=83784 cache_creation_input_tokens=456130 cache_read_input_tokens=19853801 turns=210
METER started=2026-12-23T14:36:18Z finished=2026-12-23T17:21:20Z wall_s=9902 logs_bytes=2965027 model=claude-haiku-5-5
