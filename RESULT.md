head=b0eb2ecaa6905e25008c2b849ab5a9005445b3f4
main=c7046357d1b8c0dec8aa1f968b5472cbc1260794
merged-tree=951867189c042b6d097baeb1e3db01f483f50f2b
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (failing script: tests/stress.py)
selftests rc=1 selftest_scope.py record (select --base $(merge-base) = MODE: FULL, 133 steps; gate files changed: .github/workflows/governance.yml, tools/ci/selftest_scope.py); 1 failed: verdict-bus
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

NOTE: run.sh and the self-tests ran concurrently on a 4-core box (load avg up to ~7); stress.py's failure is a CPU-time ratio budget (52.65x vs 52.44x budget) and verdict-bus took 270.6s, so both may be load-sensitive; neither was re-run. owed-reds rc=0:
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

=== run.sh log, last 60 lines (failing script tests/stress.py) ===
  ok   an idle child past the CPU limit is not killed by it
  ok   a spinning child is killed at the CPU limit
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 12c3eaaad88b7e2aff3611950c2d1221aa88ada9
       6s  python3 tests/closure.py selftest
    1079s  python3 tests/features.py
     148s  python3 tests/features_plan.py
      26s  python3 tests/features_surface.py
      25s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
    1021s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     139s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      20s  python3 tests/config_flow_steps.py
      45s  python3 tests/cycle_lane.py
      22s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      97s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     324s  python3 tests/env_drift.py --all 12c3eaaad88b7e2aff3611950c2d1221aa88ada9
    1789s  python3 tests/arch_score.py
      54s  python3 tests/arch_score_head.py
      31s  python3 tests/validate.py
      57s  python3 tests/edge.py
      71s  python3 tests/backtest.py
     254s  python3 tests/boost_drift_replay.py
     194s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     143s  node tests/card.mjs
       0s  node tests/setup_qa_render.mjs
       7s  node tests/card_drift.mjs 12c3eaaad88b7e2aff3611950c2d1221aa88ada9
     491s  python3 tests/stress.py
     126s  python3 tests/harness_headers.py
    3321s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

=== stress.py failure line ===
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 76.8 s of solver CPU against 1.5 s of reference CPU = 52.65x; budget is 52.44x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [76.8 s of solver CPU vs 1.5 s of reference CPU = 52.65x, over the 52.44x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.32x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded sol
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.54x (244x x 1.1 wobble), sweep budget 1.00x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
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

1 of 123 STRESS CHECKS FAILED
>>> FAILED: python3 tests/stress.py

=== selftests log, FAIL verdict-bus and output (lines 35-61) ===
FAIL   270.6s verdict-bus
rc refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cczEk9J3DX/origin.git'
=== selftests log, last 60 lines ===
OK       0.3s proof-watcher
OK       7.9s ref-pruner
OK       4.2s round-closeout
OK       2.7s programme-pulse
OK       1.1s record-row-generator
OK       0.2s gh-read-run
OK       0.3s resume-renderer
OK       5.8s review-packet
OK      10.5s review-carry
OK     124.1s roster-editor
OK       3.3s roster-ops-mutation-harness
OK       0.3s stamp-round-close-mutation
OK       1.9s ledger-mutation-harness
OK       0.1s mandate-guard-mutation-harness
OK       4.4s roster-library
OK       8.6s roster-sync-reconciler
OK       0.1s twin-run-reader
OK       1.8s seat-venv-recipe
OK      30.7s gh-call-log-shim
OK       1.3s cloud-setup-profile
OK      33.5s state-doc-writer
OK       4.3s outside-contract
OK     152.7s tick-loop
OK       2.7s heartbeat-andon
OK     587.9s beat-job-rows
OK       9.6s selftest-absorb
OK     268.6s hooks-setup
OK       1.2s offline-spy
OK       1.3s throwaway-git-helper
OK     197.2s merge-train
OK       0.1s head-readiness
OK       2.3s carry-check-and-the
OK      14.3s train-launcher
OK       0.5s figure-check
OK       0.1s figure-census
OK       0.3s pin-rule
OK       0.2s github-rest-client
OK       0.7s ci-prelude
OK       1.4s ci-shards
OK       0.3s gate-predicate
OK       0.5s gate-sweep
OK       0.1s code-scanning-alert-lister
OK       0.3s ruleset-cut-over-instrument
OK       0.1s sweep-driver
OK      98.7s gantt-and-verdict-audit
OK       0.1s survivor-list
OK       7.4s ci-probe-instrument
OK       0.1s code-scanning-wait
OK     260.0s ci-predictor
OK       0.2s local-alert-lister
OK       0.9s alert-lister-mutants
OK       0.0s prepr
OK       0.0s open-pr
OK       0.0s pr-args
OK       0.0s beatd
OK       0.0s update-pr
OK      17.2s selftest-scope
OK      58.7s selftest-scope-mutants
OK       0.0s unread
selftest_scope: recorded 133 step(s) into /tmp/claude-0/logs/closures.json; 1 failed ['verdict-bus'], 0 broken trace(s)
