head=7444da32766b0b213d2517600f70953bdbb833ca
target=HEAD
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
merged-tree=8f23a6f9ec0d529dc299e14bd0c97c37d481ba09
run.sh rc=1 MODE: SCOPED -- 24 script(s) run, 21 scoped out.
selftests rc=0 45 steps run (launch, the 43 steps selected by tools/ci/selftest_scope.py select, unread); 0 nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL (run.sh: 4 test scripts FAILED: features_plan.py, features_model.py, entities.py, doc_claims.py; reasons below)

Notes on this box's run:
- Head 7444da32 equals LIVE; origin/main 5f85c2f1 is already an ancestor, so the merge was a no-op.
- Setup: cloud-setup.sh --check rc=0; python 3.14.7 with numpy and homeassistant imported under tests/hastub.
- Two faults in my replay were fixed before the reported rerun: a wrong script path (replay.py not found, rc=2) and the missing selftest-scope.txt that the launch step reads (nothing was started). The selftests result above is the rerun after both fixes. The gate (run.sh) ran once and was not rerun.
- Not checked: whether the four gate failures also occur on main.
- Scoped gate (GATE_SCOPE=auto, GOLDEN_MODE=drift). Scoped-out lines are claims about measured closures; a full run is GATE_SCOPE=full ./tests/run.sh.

Failure reasons from run.log (the lines that explain each FAILED marker):
    | tests/features_plan.py -- ASSERTION
    |   FAIL where a two-floor reference opens moves the published saving, and a plan's starts open on the reference it books (hot water False)  [57.64569421936581 58.538773159250226]
    |   FAIL where a two-floor reference opens moves the published saving, and a plan's starts open on the reference it books (hot water True)  [67.52732928406266 68.42040822394708]
    |   2 of 707 FEATURE CHECKS (PLAN SEAM) FAILED
    |   >>> FAILED: python3 tests/features_plan.py
    | tests/features_model.py -- UNKNOWN (a NameError in the test script; the script prints no failure count)
    |   Traceback (most recent call last):
    |     File "tests/features_model.py", line 14588, in <module>
    |       _oy_ev.record_of(_oy_fmark._learned).windows == 0, f"windows={_oy_ev.record_of(_oy_fmark._learned).windows}")
    |   NameError: name '_oy_ev' is not defined
    |   >>> FAILED: python3 tests/features_model.py
    | tests/entities.py -- ASSERTION
    |   FAIL a mutant swapped into a worker tree within one mtime second runs as the mutant, and the baseline after its restore runs green, in both orders and through null_edit, the drive and verify_eight.py's worker swapping through it; a bare write of the same sequences reads the cached bytecode  [swapped={'eager': (0, 1, 0), 'lazy': (1, 0), 'null': (1, 0)} bare={'eager': (0, 1, 0), 'lazy': (1, 0)} drive=[(True, ['p.write_text'])] seat=[(True, [])]]
    |   1 of 3497 ENTITY CHECKS FAILED
    |   >>> FAILED: python3 tests/entities.py
    | tests/doc_claims.py -- ASSERTION
    |   FAIL README.md has no bare-relative target and each mermaid block has its current figure above a closed <details>  [mermaid block 2: its text differs from the one docs/img/readme/mermaid-setup-flow.png was rendered from; rerun render_mermaid.mjs]
    |   FAIL every surface has its home, or a reasoned exemption that still names one  [entity 'button.Learning Finalize Debug Collection' (Learning Finalize Debug Collection): no home on README.md: the row's disabled-by-default disagrees]
    |   2 of 494 checks FAILED
    |   >>> FAILED: python3 tests/doc_claims.py

Last 60 lines of the gate log (run.sh rc=1):
    |        1s  python3 tests/env_drift.py --claims-only 5f85c2f1743fcf3e5db7ce83e10010721040c5d1
    |        6s  python3 tests/closure.py selftest
    |     1406s  python3 tests/features.py
    |     1840s  python3 tests/features_plan.py
    |      168s  python3 tests/features_surface.py
    |       89s  python3 tests/features_inputs.py
    |      517s  python3 tests/features_model.py
    |      250s  python3 tests/features_actuation.py
    |        8s  python3 tests/features_cycle.py
    |     1418s  python3 tests/entities.py
    |       38s  python3 tests/setup_check.py
    |       16s  python3 tests/block_duty.py
    |        2s  python3 tests/boost_duration.py
    |      478s  python3 tests/doc_claims.py
    |       53s  python3 tests/config_flow_steps.py
    |       10s  python3 tests/assistant.py
    |       42s  python3 tests/structure.py
    |       25s  python3 tests/typing_ruler.py
    |       16s  python3 tests/manual_plan.py
    |       17s  python3 tests/guard_pins.py
    |        2s  python3 tests/debug_collect.py
    |      158s  python3 tests/finite_boundary.py
    |       82s  python3 tests/class_ratchet.py
    |        6s  python3 tests/layout.py
    |        7s  python3 tests/plan_view.py
    |      252s  node tests/card.mjs
    |      217s  python3 tests/harness_headers.py
    |     6866s  TOTAL (3 lane(s))
    | 
    | ########## NOT RUN: scoped out of this gate ##########
    |   tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 177 files)
    |   tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 206 files)
    |   tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 68 files)
    |   tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 162 files)
    |   tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 183 files)
    |   tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 160 files)
    |   tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 208 files)
    |   tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 66 files)
    |   tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 278 files)
    |   tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 161 files)
    |   tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
    |   tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 280 files)
    |   tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
    |   tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
    |   tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
    |   tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 69 files)
    |   tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 159 files)
    |   tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 75 files)
    |   tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 66 files)
    |   tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 166 files)
    |   tests/layout.py          ran anyway -- run_always, so no scope skips it
    | 
    |   Each line above is a claim that no file changed by this branch is in
    |   that script's MEASURED closure (tests/closures.json, recorded by
    |   tests/derive_closures.sh from real instrumented runs). The claim is
    |   re-checked in full: every push to main touching production runs this
    |   suite unscoped, so a closure that is wrong turns main red at that push.
    |   Run everything here and now with: GATE_SCOPE=full ./tests/run.sh
    | 
    | 4 TEST SCRIPT(S) FAILED

Self-test replay, one row per step (step, rc, seconds):
    | launch	0	0
    | policy-lint-mutants	0	273
    | fragment-check	0	0
    | round-metrics	0	84
    | owner-only-channel	0	104
    | early-red-replay	0	0
    | field-coverage	0	22
    | push-script-decisions	0	1
    | app-push	0	63
    | dependency-graph-census	0	0
    | verdict-bus	0	196
    | budget-raise-gate	0	10
    | codeql-leg-scope	0	0
    | temp-or-machine-path	0	2
    | push-names-the-host	0	19
    | orchestrator-tick	0	5
    | selftest-wiring	0	44
    | review-strength-enumerator	0	6
    | critical-path-and-flow	0	2
    | self-tests-outside-seat	0	579
    | cloud-relay	0	247
    | record-row-generator	0	0
    | review-packet	0	5
    | review-carry	0	5
    | roster-library	0	3
    | outside-contract	0	5
    | tick-loop	0	118
    | beat-job-rows	0	71
    | selftest-absorb	0	4
    | throwaway-git-helper	0	0
    | merge-train	0	88
    | ci-prelude	0	0
    | ci-shards	0	0
    | survivor-list	0	0
    | mutant-router	0	0
    | ci-probe-instrument	0	3
    | ci-predictor	0	272
    | prepr	0	1191
    | open-pr	0	0
    | pr-args	0	0
    | beatd	0	0
    | update-pr	0	0
    | dev-controls	0	0
    | selftest-scope	0	15
    | unread	0	0
TOKENS input_tokens=232 output_tokens=64328 cache_creation_input_tokens=241394 cache_read_input_tokens=10433351 turns=115
METER started=2026-12-30T10:17:36Z finished=2026-12-30T14:04:36Z wall_s=13620 logs_bytes=3411690 model=claude-haiku-5-5
