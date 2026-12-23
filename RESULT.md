head=f69199b5b860ce6e0053756a4e83bc0db3f36ca3
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=45ba9ec5753ed3d499436f8cf088a9c719c04912
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 9 scoped out.
selftests rc=0 scope launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## What failed

One script of the gate, tests/stress.py; every other script it ran passed. PR head unchanged at report time; main was already an ancestor of HEAD, so the merge was a no-op.

- stress.py inside run.sh (after the other lanes): rc=1
- stress.py re-run alone under the ciproxy lease, after every other check had ended: rc=1 (the result)

Both runs' FAIL lines:

run.sh:
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [129.4 s of solver CPU vs 1.9 s of reference CPU = 69.66x, over the 68.54x budget]
1 of 133 STRESS CHECKS FAILED
alone:
  FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 12426 ms of CPU = 422x the 29.4 ms reference measured beside it (budget 387x)]
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [122.8 s of solver CPU vs 1.7 s of reference CPU = 71.83x, over the 68.54x budget]
2 of 133 STRESS CHECKS FAILED

Context lines, run.sh then alone (the baseline is main's solve, captured on this box beside each run):

[run]
  reference solve over the sweep: 26.9 / 30.3 / 61.0 ms of CPU (min/median/max of 61 samples); the same samples in wall clock: 26.9 / 30.3 / 61.1 ms -- the wall spread is the machine's load, the CPU spread is all the guard has to tolerate
  whole-solve CPU: median 1.023x of the baseline beside this run over 54 of 54 covered scenarios, on work the counts vouch for; factor 1.414x
  whole sweep: 129.4 s of solver CPU against 1.9 s of reference CPU = 69.66x; budget is 68.54x
  detection on THIS machine: per-scenario ceiling 1.17x (352x x 1.1 wobble), sweep budget 0.98x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
[stress2]
  reference solve over the sweep: 27.7 / 29.6 / 54.2 ms of CPU (min/median/max of 61 samples); the same samples in wall clock: 27.7 / 29.8 / 54.2 ms -- the wall spread is the machine's load, the CPU spread is all the guard has to tolerate
  whole-solve CPU: median 0.988x of the baseline beside this run over 54 of 54 covered scenarios, on work the counts vouch for; factor 1.414x
  whole sweep: 122.8 s of solver CPU against 1.7 s of reference CPU = 71.83x; budget is 68.54x
  detection on THIS machine: per-scenario ceiling 0.92x (352x x 1.1 wobble), sweep budget 0.95x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above

Reading: neither run shows a slowdown against main. The median solve is at 1.023x and 0.988x of main's, measured beside it, and the script itself puts its sweep detection on this machine at 0.98x and 0.95x, below 1. That points at this box's ratio to the fixed 68.54x budget rather than at the diff. It is an inference: stress.py was not run at main here.

## Replay notes

- The self-tests ran in a second worktree at the same merged commit, beside the gate, with GH_TOKEN, GITHUB_TOKEN and the GIT_AUTHOR_*/GIT_COMMITTER_* variables unset, as the CI job has none. 83 selected steps, plus scope, launch and unread.
- A first alone attempt at stress.py died on import (no homeassistant module): it lacked the PYTHONPATH run.sh exports. That was the replay's fault, is not counted, and was re-run with it.
- The alone run used the gate's environment, OMP_NUM_THREADS unset; the CI fast step pins it to 1.
- The heartbeat (one small push per 10 minutes) and this session's process ran during both stress runs.
- merge_train.py owed-reds rc=0: tests / coverage-ratchet;tests / fast (3.14);tests / mutation;tests / typing;validate / validate-hacs
- The model field below is left out by this session's own rules.

## run.sh log, last 60 lines

```

########## wall clock ##########
       0s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
       5s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1311s  /opt/hpo/venv-ci/bin/python3 tests/features.py
    1059s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      83s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      51s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      38s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       6s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1480s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      15s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     246s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      46s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       3s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     163s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      46s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      23s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
       9s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      11s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     128s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      60s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       3s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     371s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
    2645s  /opt/hpo/venv-ci/bin/python3 tests/arch_score.py
      90s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
     304s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     212s  node tests/card.mjs
       9s  node tests/card_drift.mjs c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
     826s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     211s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    5837s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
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
  winter_extreme/1z/dhw              RSS peak   126.3 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   126.3 MiB, attributable   0.5 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   126.3 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   126.3 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   126.3 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   126.3 MiB, attributable   0.5 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   126.3 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   126.3 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39189 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 60.2 B/solve over 60 solves; 2178.0 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.7 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/pv+cycle; shoulder/tariff; shoulder/tariff+cycle; shoulder/tariff+pv; shoulder/tariff+pv+cycle; summer/1z/dhw; summer/1z/dhw/fuse-cap; summer/1z/space; summer/1z/space/valve; summer/2z/dhw; summer/2z/dhw/pin-off; summer/2z/space; summer/2z/space/valve-direct-slab; summer/2z/space/wood-two-tank; summer_negative/1z/dhw; summer_negative/1z/space; summer_negative/2z/dhw; summer_negative/2z/space; typical_slab/shoulder; typical_slab/winter; winter/1z/dhw; winter/1z/space; winter/1z/space/pin-off; winter/2z/dhw; winter/2z/space; winter/cycle; winter/pv; winter/pv+cycle; winter/tariff; winter/tariff+cycle; winter/tariff+pv; winter/tariff+pv+cycle; winter_extreme/1z/dhw; winter_extreme/1z/space; winter_extreme/2z/dhw; winter_extreme/2z/space; winter_mild/1z/dhw; winter_mild/1z/space; winter_mild/2z/dhw; winter_mild/2z/space
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 122.8 s of solver CPU against 1.7 s of reference CPU = 71.83x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [122.8 s of solver CPU vs 1.7 s of reference CPU = 71.83x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.92x (352x x 1.1 wobble), sweep budget 0.95x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

2 of 133 STRESS CHECKS FAILED
```

TOKENS input_tokens=80 output_tokens=22396 cache_creation_input_tokens=152695 cache_read_input_tokens=3488137 turns=41
METER started=2026-12-23T03:05:57Z finished=2026-12-23T05:00:32Z wall_s=6875 logs_bytes=3052218 model=withheld
