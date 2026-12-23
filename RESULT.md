head=0fb93c2a50652ffdb0c7982e35027870ee5cd3d0
target=0fb93c2a50652ffdb0c7982e35027870ee5cd3d0
main=a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3
merged-tree=81e41b86a0058a3cdbc955cc2476be1d19862881
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 5 scoped out.
selftests rc=0 policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## The one failing script: tests/stress.py (every other selected gate script passed)
In-gate run (lane 'alone on the box'), rc=1:
```
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [163.3 s of solver CPU vs 2.2 s of reference CPU = 74.17x, over the 68.54x budget]
```
Re-run alone under the gate lease, label ciproxy, rc=1 (the result reported):
```
  FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 14510 ms of CPU = 425x the 34.2 ms reference measured beside it (budget 387x)]
```
The two runs failed different CPU-cost guards: the sweep guard that failed in the gate passed in the alone run. No control run on main was made, so whether this is the diff or this machine is not established here.

## Notes
- Orchestrator NOTE 1 followed: the run on 0ecc51f4 was stopped before it finished and is not reported; this is the new head, which already contained origin/main (the merge was a no-op).
- Self-tests ran in two concurrent lanes, each in its own worktree of the merged commit, with one shared RUNNER_TEMP, launch first and unread last. PY for regret-oracle was unset (the step's own fallback), not the 3.14 CI sets up.
- brief_lint, structure, policy_lint and no-copies ran in a further worktree of the same commit.
- The METER line's model id is withheld: this session's harness forbids writing one to a repository.

## owed-reds (print only)
```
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
```

## run.sh, last 60 lines
```

########## wall clock ##########
       2s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3
       7s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1617s  /opt/hpo/venv-ci/bin/python3 tests/features.py
     818s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      58s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      40s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      28s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1345s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      20s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     272s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      46s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       5s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     193s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      50s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      33s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
      10s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/open_meteo.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      15s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     153s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      77s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
      10s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     689s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3
     116s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
     111s  /opt/hpo/venv-ci/bin/python3 tests/validate.py
     149s  /opt/hpo/venv-ci/bin/python3 tests/edge.py
     168s  /opt/hpo/venv-ci/bin/python3 tests/backtest.py
     445s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
     388s  /opt/hpo/venv-ci/bin/python3 tests/optimality.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     198s  node tests/card.mjs
       7s  node tests/card_drift.mjs a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3
    1104s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     247s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    6166s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
```

## stress.py alone, last 60 lines
```
  winter_extreme/1z/dhw              RSS peak   111.1 MiB, attributable   0.0 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   111.1 MiB, attributable   0.0 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   111.1 MiB, attributable   0.0 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   111.1 MiB, attributable   0.0 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   111.1 MiB, attributable   0.0 MiB, traced   3.3 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   111.1 MiB, attributable   0.0 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   111.1 MiB, attributable   0.0 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   111.1 MiB, attributable   0.0 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39499 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.11 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 57.2 B/solve over 60 solves; 2102.2 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.0 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 143.3 s of solver CPU against 2.1 s of reference CPU = 68.38x; budget is 68.54x
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.91x (352x x 1.1 wobble), sweep budget 1.00x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

TOKENS input_tokens=93 output_tokens=21925 cache_creation_input_tokens=122319 cache_read_input_tokens=5375570 turns=49
METER started=2026-12-23T03:54:26Z finished=2026-12-23T06:33:12Z wall_s=9526 logs_bytes=3490806 model=withheld
