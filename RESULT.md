VERDICT: INCOMPLETE (not all steps finished; see below)

Box m2-suite-b. Head 960fe257160de808328b51f3c9435e398dc3452e, GOLDEN_MODE=drift, GOLDEN_REF=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base with origin/main).

## Run 1: 34 scripts, four at a time (rc from exit code, seconds from wall clock)

| script | rc | seconds |
|---|---|---|
| arch_score | 0 | 2431 |
| arch_score_head | 0 | 283 |
| assistant | 0 | 16 |
| backtest | 0 | 239 |
| block_duty | 0 | 29 |
| boost_drift_replay | 0 | 619 |
| boost_duration | 0 | 1 |
| card | 0 | 704 |
| card_drift | 0 | 13 |
| class_ratchet | 1 | 160 |
| closure_selftest | 0 | 7 |
| cycle_lane | 1 | 295 |
| debug_collect | 0 | 3 |
| deployment_shape | 0 | 6 |
| doc_claims | 0 | 827 |
| edge | 0 | 145 |
| env_drift_all | 0 | 939 |
| env_drift_claims | 0 | 1 |
| features_cycle | 0 | 15 |
| finite_boundary | 0 | 311 |
| frontend | 0 | 0 |
| ha_contract | 0 | 1 |
| harness_headers | 1 | 726 |
| layout | 0 | 20 |
| manual_plan | 0 | 24 |
| md_tables | 0 | 1 |
| open_meteo | 0 | 0 |
| plan_view | 0 | 7 |
| setup_check | 0 | 61 |
| setup_qa_render | 0 | 1 |
| solar_alignment | 0 | 1 |
| structure | 0 | 61 |
| typing_ruler | 1 | 35 |
| validate | 0 | 118 |
| wood_advisor | 0 | 1 |

Not in this box (another box runs them): stress.py, features.py, features_plan.py, guard_pins.py, features_surface.py, config_flow_steps.py, features_model.py, features_dhw.py, features_actuation.py, features_inputs.py, optimality.py.
Not run in this box: golden.py (the runner skips it in drift mode), rolling.py (needs SLOW=1).

## FAIL lines (run 1)

- class_ratchet: `FAIL N-silent-zero: seams=53 above its recorded 52 (#3758): a new seam of the class; close it, or name why it is not one`
- cycle_lane: `FAILED 5 of 30 checks` (winter/1z/space, winter/1z/dhw, winter/2z/dhw, heavy_old/shoulder, winter/cycle; loop_calls over limit)
- harness_headers: `6 of 120 HARNESS HEADER CHECKS FAILED`
  - round3/D5/option_doc_coverage.py: wood_economics_doc_lines header '10', printed '12'
  - round4/D7/sysid_estimator_frontier.py: cpu=389.9s against 240s bound
  - round4/D9/h7_memory_gate.py: scenarios_* header '54', printed '55' (4 checks)
- typing_ruler: `2 of 10 typing-ruler checks FAILED` (errors and by_code[arg-type] did not grow, recorded 0, measured 2); `1 of 12 typing-ruler source checks FAILED` (pinned census under HPO_TYPING_PYTHON, /opt/hpo/venv-ha/bin/python, exited 1)

Tracebacks in doc_claims and features_cycle are the planted-failure controls of those scripts; their rc is 0.

## Reruns of the four red scripts (alone, and at origin/main dfbf802919299ce411797f86236c64797bddbb83)

| script | head alone | origin/main | verdict |
|---|---|---|---|
| class_ratchet | 1 | 0 | head only: N-silent-zero seams=53 above recorded 52 (#3758) |
| cycle_lane | 1 | 0 | head only: FAILED 5 of 30 checks (loop_calls over limit) |
| typing_ruler | 1 | 0 | head only: errors and arg-type grew 0 to 2; pinned census under /opt/hpo/venv-ha exited 1 |
| harness_headers | 1 (6 of 120) | 1 (1 of 120) | red on both; head has 5 more failing checks |

Entities (clean worktree of head, run alone): ALL 3501 ENTITY CHECKS PASSED.

## Not finished

- Not run: env_drift.py --all against origin/main, the tools/policy lints (policy_lint.mjs, brief_lint.mjs), tests/closure.py check, and self-tests of the tool files the diff touches.
- Environment note: the suite ran with python3 3.14 in the checkout root with PYTHONPATH=tests:tests/hastub, not /opt/hpo/venv-ci/bin/python as the seat-comms NOTE asked. That NOTE arrived after the run had started; the four reds were rerun with the same interpreter, so the reruns do not settle whether the interpreter caused them.
