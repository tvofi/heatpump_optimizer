Harden CI against two transient non-code runner flakes without widening any budget, raising any cap, or weakening any detector:

1. `tests/replay.py` (`cycle_cost` transient CPU/loop noisy-neighbor spikes):
   - Extract `cpu_spike_only`, `arms_detected`, and `should_confirm_cpu_spike` and run a strictly bounded 1x confirmation re-measure inside `grade_ran` ONLY when a fixture not in `COST_ARMS_SKIPPED` passes all functional/coverage checks (`cycles`, `entities`, `results`) and all 3 doubled arms (`cpu`, `memory`, `loop`), and fails `clean` strictly on `cpu_ratio` or `loop_cpu_ratio` ceiling overruns (`" over its budget "`).
   - Keep `COST_BUDGETS`, `COST_CLASS_BUDGETS`, and all 3 doubled arms completely unchanged so persistent 2x regressions fail 2/2 loudly and non-spike failures (`peak_kib`, floor `"cannot see"`, functional errors, or missing/failed doubled arms) never trigger confirmation.
   - Add `control:cycle_cost:cpu_spike_confirmation` in `controls()` testing single-spike recovery and negative/null controls.

2. `tools/ci/gate.py` (`refresh` stale `budget-raise-gate` failure auto-rerun):
   - Extract `_stale_budget_raise_jobs` and extend `refresh` (and `main --refresh` `review.state` capture) so that when an approving `pull_request_review` (`review_state` approved, `action` not `dismissed`) runs at a live non-fork PR head, completed same-SHA `pull_request` runs at `run_attempt == 1` whose only failing jobs are `budget-raise-gate / budget-raise-gate` (with optional `gate` failure) and whose `budget-raise-gate` job started before this review event receive a single-shot `POST .../runs/{id}/rerun-failed-jobs` request.
   - Bounded by `run_attempt == 1`, `event == "pull_request"`, `seen` run ID deduplication, and `review_ok` so unapproved/commented/dismissed reviews or real test/contract failures never loop or auto-rerun.
   - Add positive and null control tests in `tools/ci/gate.py --self-test` covering `refresh` and `main --refresh`.

Verification observed at HEAD:
- `python3 -I tools/ci/gate.py --self-test`: 159 checks, 0 failed.
- `replay.controls()`: 45 checks, 0 failed.
- `python3 tests/comment_ratchet.py`: OK.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED (zero metric growth).
- `python3 -I tools/ci/selftest_scope.py --self-test` (`173 checks, 0 failed`) and `static` (`133 gated step(s), 0 problem(s)`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: 0 red checks predicted.
- `node tools/policy/policy_lint.mjs`: 0 errors across 58 policy files (`96` fixture errors / `277` pins hold).
- `PYTHONPATH=tests:tests/hastub python3 tests/doc_claims.py`: ALL 473 checks PASSED.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: 0 new unpinned sites (`38 of 38` closures pinned).

## Head

`4d58bb5fb076122d3f2fafb2e7d468fc8cf83dbc`

## Mutation proof

Run via `tools/audit/seat/mutant_run.py`:
- `python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --cmd "python3 -I tools/ci/gate.py --self-test" --mutant "tools/ci/gate.py:438 GUARD_OFF" --mutant "tools/ci/gate.py:439 CONST_SWAP" --mutant "tools/ci/gate.py:395 GUARD_OFF"`:
  - `PROOF tools/ci/gate.py:438 GUARD_OFF: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/gate.py:439 CONST_SWAP: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/gate.py:395 GUARD_OFF: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
- `tools/audit/seat/mutant_run.py --spec` against `replay.controls()` (`tests/replay.py`):
  - `SURVIVED NULL`
  - `KILLED disable_cpu_spike_confirm` (`should_confirm_cpu_spike` -> `False`)
  - `KILLED skip_loop_guard_confirm_all` (`cpu_spike_only` -> `True`)

## Null control

- Unmodified `origin/main` (`93c408370c8b2b82da9c9eed10ca95df98eaedb2`): `tests/replay.py:grade_ran` failed immediately on a single transient `cpu_ratio` / `loop_cpu_ratio` spike; `tools/ci/gate.py:refresh` skipped every completed run whose `gate` conclusion was not `"success"`, leaving stale `budget-raise-gate` failures blocked until manual rerun.
- `tests/replay.py` negative/null controls (`control:cycle_cost:cpu_spike_confirmation`): persistent 2x `cpu_ratio` and `loop_cpu_ratio` regressions execute 1 confirmation re-measure (`calls == 1`) and still fail `cycle_cost` (`failures > 0`); `peak_kib` overruns, floor `"cannot see"` failures, functional invariant failures (`comfort`), missing doubled arms, and `COST_ARMS_SKIPPED` fixtures execute zero re-measures (`calls == 0`) and fail immediately. Standalone macOS Accelerate BLAS run (`tests/replay.py --fixture tests/replay/synthetic-dhw-only.json`) also observed the bounded 1x path fail loudly when `ref31` (`2.084` budget) repeated (`2.492` -> confirm `2.383` -> `FAIL synthetic-dhw-only.json: cycle_cost`).
- `tools/ci/gate.py --self-test` null controls: `refresh` and `main --refresh` post zero `rerun-failed-jobs` requests when `run_attempt >= 2`, when a real test (`tests / fast`), `pr-contract / pr-contract`, or skipped required job (`tests / browser`) fails beside `budget-raise-gate`, when `gate` fails alone, when `budget-raise-gate` `started_at >= event_at`, when `head_sha` differs, when `event != "pull_request"`, on non-review `pull_request` events, or on `commented` / `dismissed` reviews.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
