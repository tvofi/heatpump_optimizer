head=28028f372e787f698fe291b7a56f96605712d674
target=28028f372e787f698fe291b7a56f96605712d674
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=e8ce43ec13432379384ead1a87d5b7d368f6dda5
run.sh rc=1 MODE: SCOPED -- 40 script(s) run, 4 scoped out.
selftests rc=0 policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Failures

`tests/stress.py` failed in the gate and again alone under the lease; its result is the alone run's, rc=1.
`tests/harness_headers.py` failed in the gate (rc=1) and passed alone (rc=0); the alone run is for information, run.sh's rc stands.
Both are CPU-cost bounds. No control was run at main, so neither is attributed to this diff or to this box.

FAIL lines, stress.py in the gate:
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [124.3 s of solver CPU vs 1.8 s of reference CPU = 68.90x, over the 68.54x budget]
FAIL lines, stress.py alone (rc=1):
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [132.4 s of solver CPU vs 1.7 s of reference CPU = 76.60x, over the 68.54x budget]
FAIL lines, harness_headers.py in the gate:
  FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=247.7s against 240s (50% of its 480s bound)]
harness_headers.py alone (rc=0): ALL 112 HARNESS HEADER CHECKS PASSED

## Notes

- origin/main was already an ancestor of the head, so the merge was a no-op. main has since moved to a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3, which was not tested.
- The gate, the light checks and the self-tests ran in three worktrees at the same commit, because some self-tests write into the checkout. The gate overlapped the self-test replay until about 03:54 UTC; stress.py and harness_headers.py ran after it ended. The seat heartbeat ran throughout, including the alone runs.
- Self-tests: all 83 selected, plus launch and unread, rc 0.
- owed-reds (print only):
    arch-score / arch-score
    budget-raise-gate / budget-raise-gate
    codeql / Analyze (actions)
    codeql / Analyze (javascript-typescript)
    codeql / Analyze (python)
    gate
    governance / env-matrix
    governance / policy-docs
    governance / wave-script
    hassfest / hassfest
    pr-contract / pr-contract
    tests / arch-instrument
    tests / briefs
    tests / browser
    tests / closure-scope
    tests / closures
    tests / coverage
    tests / coverage-ratchet
    tests / fast (3.14)
    tests / mutation
    tests / typing
    validate / validate-hacs

## run.sh, last 60 lines
```

########## wall clock ##########
       2s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
       6s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1490s  /opt/hpo/venv-ci/bin/python3 tests/features.py
     961s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      63s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      47s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      32s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       6s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1163s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      17s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     228s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      35s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     174s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      54s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      31s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
       9s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      12s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     147s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      68s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     538s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
    2147s  /opt/hpo/venv-ci/bin/python3 tests/arch_score.py
      77s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
      70s  /opt/hpo/venv-ci/bin/python3 tests/validate.py
      78s  /opt/hpo/venv-ci/bin/python3 tests/edge.py
     128s  /opt/hpo/venv-ci/bin/python3 tests/backtest.py
     403s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
     346s  /opt/hpo/venv-ci/bin/python3 tests/optimality.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     242s  node tests/card.mjs
       9s  node tests/card_drift.mjs c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
     987s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     286s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    5842s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
```

## stress.py alone, last 60 lines
```
  winter_extreme/1z/dhw              RSS peak   125.9 MiB, attributable   0.4 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   125.9 MiB, attributable   0.4 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   125.9 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   125.9 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   125.9 MiB, attributable   0.4 MiB, traced   3.3 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   125.9 MiB, attributable   0.4 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   125.9 MiB, attributable   0.4 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   125.9 MiB, attributable   0.4 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39503 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 143.7 B/solve over 60 solves; 2193.1 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.5 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 132.4 s of solver CPU against 1.7 s of reference CPU = 76.60x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [132.4 s of solver CPU vs 1.7 s of reference CPU = 76.60x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.05x (352x x 1.1 wobble), sweep budget 0.89x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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
```

TOKENS input_tokens=98 output_tokens=30389 cache_creation_input_tokens=189464 cache_read_input_tokens=3758200 turns=49
METER started=2026-12-23T02:50:25Z finished=2026-12-23T04:49:03Z wall_s=7118 logs_bytes=3092044 model=withheld
