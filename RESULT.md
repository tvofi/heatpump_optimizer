head=bd5117ce666415f8c24a7d0e7f935cf86ccf7a31
target=HEAD
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=64739555ff655a53e3d9d6d8c936573083cf232e
run.sh rc=1 MODE: SCOPED -- 42 script(s) run, 2 scoped out.
selftests rc=0 policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
stress (alone, after the gate lock) rc=1; the first in-gate run of stress.py FAILED at 1017s (see runsh.log)
VERDICT: FAIL

Notes: run.sh was started with --trace off. The scope step ran before launch so launch could see the selection. Uses-steps (checkout, setup-node, setup-python, artifact uploads) were not replayed; regret-oracle PY set to the venv python3. Detached self-tests (prepr, open-pr, pr-args, beatd, update-pr) ran through launch and their logs show passes. app-approval and verdict-bus ran after run.sh finished.

Stress failures, lone run (7 of 133): winter_mild/2z/space and winter/tariff+pv+cycle over recorded budget; production-call coverage 5 of 20 families (x2); warm solver-work coverage 5 of 20; solver-work sweep coverage 14 of 54 (floor 40); sweep CPU 72.79x over 68.54x budget; shoulder cheaper than holding setpoint 4.76 vs 3.96.

=== run.sh rc=1: last 60 lines of runsh.log ===

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only ed93672c04138000de371b57df5c5c09f228bab3
       4s  python3 tests/closure.py selftest
    1754s  python3 tests/features.py
    1137s  python3 tests/features_plan.py
      85s  python3 tests/features_surface.py
      58s  python3 tests/features_inputs.py
      61s  python3 tests/features_model.py
       7s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1555s  python3 tests/entities.py
      20s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     416s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      38s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
     188s  python3 tests/cycle_lane.py
      47s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
      11s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     148s  python3 tests/finite_boundary.py
      90s  python3 tests/class_ratchet.py
      11s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     364s  python3 tests/env_drift.py --all ed93672c04138000de371b57df5c5c09f228bab3
    1871s  python3 tests/arch_score.py
     100s  python3 tests/arch_score_head.py
      42s  python3 tests/validate.py
      59s  python3 tests/edge.py
      87s  python3 tests/backtest.py
     339s  python3 tests/boost_drift_replay.py
     527s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     257s  node tests/card.mjs
       9s  node tests/card_drift.mjs ed93672c04138000de371b57df5c5c09f228bab3
    1017s  python3 tests/stress.py
     256s  python3 tests/harness_headers.py
    6956s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

=== stress alone rc=1: last 60 lines of stress_alone.log ===
  winter_extreme/1z/dhw              RSS peak   128.6 MiB, attributable   0.3 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   128.6 MiB, attributable   0.3 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   128.6 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   128.6 MiB, attributable   0.3 MiB, traced   2.1 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   128.6 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   128.6 MiB, attributable   0.3 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   128.6 MiB, attributable   0.3 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   128.6 MiB, attributable   0.3 MiB, traced   2.1 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39414 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 37.8 B/solve over 60 solves; 2149.2 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.2 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 144.4 s of solver CPU against 2.0 s of reference CPU = 72.79x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [144.4 s of solver CPU vs 2.0 s of reference CPU = 72.79x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.58x (352x x 1.1 wobble), sweep budget 0.94x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  FAIL shoulder: cheaper than holding the setpoint  [4.76 vs 3.96]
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

7 of 133 STRESS CHECKS FAILED

TOKENS input_tokens=312 output_tokens=50025 cache_creation_input_tokens=172381 cache_read_input_tokens=16040858 turns=154
METER started=2026-12-23T16:27:12Z finished=2026-12-23T19:34:14Z wall_s=11222 logs_bytes=3170865 model=claude-haiku-5-5
