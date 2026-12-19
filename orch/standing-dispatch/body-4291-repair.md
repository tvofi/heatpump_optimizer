Harden CI against two transient non-code runner flakes without widening any budget, raising any cap, or weakening any detector, and resolve all three Round-1 review findings:

1. `tests/replay.py` (`cycle_cost` transient CPU/loop noisy-neighbor spikes):
   - Extract `cpu_spike_only`, `arms_detected`, and `should_confirm_cpu_spike` and run a strictly bounded 1x confirmation re-measure inside `grade_ran` ONLY when a fixture not in `COST_ARMS_SKIPPED` passes all functional/coverage checks (`cycles > 0 and entities > 0`, empty `results`) and all 3 doubled arms (`cpu`, `memory`, `loop`), and fails `clean` strictly on `cpu_ratio` or `loop_cpu_ratio` ceiling overruns (`" over its budget "`).
   - Keep `COST_BUDGETS`, `COST_CLASS_BUDGETS`, and all 3 doubled arms unchanged so persistent 2x regressions fail 2/2 loudly and non-spike failures (`peak_kib`, floor `"cannot see"`, functional errors, zero `cycles`/`entities`, missing/failed doubled arms, `short_doubling`, or `COST_ARMS_SKIPPED` fixtures) never trigger confirmation.
   - Expand `control:cycle_cost:cpu_spike_confirmation` in `controls()` to pin clean passing fixtures (`bool(offenders)` -> `calls == 0`), `COST_ARMS_SKIPPED` with non-empty 3-arm `hots` + `graded`, `short_doubling` on both `cpu` and `loop` arms, and `cycles == 0` / `entities == 0`.

2. `tools/ci/gate.py` (`refresh` stale `budget-raise-gate` failure auto-rerun):
   - Fix `_stale_budget_raise_jobs` so non-required jobs (`name not in req and name not in ("prelude", "gate") and not shards.is_fast(name)`) are ignored cleanly regardless of whether they conclude `"skipped"` or `"failure"` (allowing real `CI code` runs where non-required `tests / nightly-status` fails alongside `budget-raise-gate` + `gate` to auto-rerun, while still rejecting `in_progress`, `cancelled`, and any failing/skipped required/fast/`prelude`/`gate` job).
   - Fail closed in `refresh` and `main --refresh` when `review_state` is missing (`None`), empty (`""`), or anything other than `"approved"` (case-insensitive) on `pull_request_review` events, and record `review_state` on every `pull_request_review` invocation in `main --refresh` rather than skipping empty/missing payloads.
   - Expand `tools/ci/gate.py --self-test` to pin `in_progress` and `cancelled` `budget-raise-gate` job conclusions, real sharded `CI code` payloads with failing non-required `tests / nightly-status` and skipped/failing `instrument-self-tests`, and `missing` / `None` / `""` / `changes_requested` / `commented` / `dismissed` / `APPROVED` `review_state` cases.

Verification observed at HEAD (`50f4e0cd9de1d1b11a00895ec7199ceb90830431`):
- `python3 -I tools/ci/gate.py --self-test`: `180 checks, 0 failed`.
- `replay.controls()`: `45 checks, 0 failed`.
- Real GitHub Actions API job payloads via `gh api`: `_stale_budget_raise_jobs` returns `True` on `run=49229151933 att=2` (`tests / nightly-status` + `budget-raise-gate` + `gate` failing), `run=46135118033 att=1` (`tests / nightly-status` + `budget-raise-gate` + `gate` failing), and `run=46135120214 att=1` (`budget-raise-gate` + `gate` failing).
- `python3 tests/comment_ratchet.py`: `OK` (`long_units_base=2262 long_units_head=2262`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (zero metric growth).
- `python3 tools/audit/machinery_ratchet.py --self-test && python3 tools/audit/machinery_ratchet.py --check --base origin/main`: `72 checks, 0 failed`, `nonproduction_merges 431 <= 454 + band 5`, `churn_per_kilo_product_lines 19073 <= 34898 + band 3636`.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `python3 tests/layout.py --base origin/main`: `GUARD: 0 refusal(s) against 68501a2054e4`, `layout self-test: ok`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 68501a2054e4`.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`: `0 new unpinned site(s) against 68501a2054e48a4d479fad2c41ff25f5ce6fa13e`, `PIN KILLED: nothing to pin`.
- `PYTHONPATH=tests:tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `python3 -I tools/ci/shards.py --self-test`, `prelude.py --self-test`, `sweep.py --self-test`, `selftest_scope.py --self-test`, `selftest_scope.py static`, `tools/audit/seat/selftest_wiring.py --check`, `tools/policy/budget_raise_gate.py --base origin/main --head 50f4e0cd9de1d1b11a00895ec7199ceb90830431 --pr 4291`: all passed (`28`, `168`, `165`, `185` checks, `133 gated step(s)`, `162 wired`, `budget_raises=0`).

## Head

`3858f6e476f8f7e72d29228cc6bc216fc549f092` merges the authored code head `50f4e0cd9de1d1b11a00895ec7199ceb90830431`.

`50f4e0cd9de1d1b11a00895ec7199ceb90830431` repairs all three Round-1 review findings on top of `f4705ab1da2609e5a6ec218df383e707e795d4f1` (merging `origin/main` `68501a2054e48a4d479fad2c41ff25f5ce6fa13e` into `7aad44c4fe75bfc1b60e37ac43c37a581920301e`).

`7aad44c4fe75bfc1b60e37ac43c37a581920301e` adds one commit containing only this PR's own delivery row (`dev/programme/delivery/4291.md`) on top of `4d58bb5fb076122d3f2fafb2e7d468fc8cf83dbc`.

## Mutation proof

Run via `tools/audit/seat/mutant_run.py`:
- `python3 -I tools/audit/seat/mutant_run.py --diff origin/main...HEAD --path tools/ci/gate.py --cmd "python3 -I tools/ci/gate.py --self-test" --report-only`: every production-logic mutant across lines 380-479 was killed (`392 GUARD_OFF`, `393 RETURN_DEL`, `393 CONST_SWAP`, `395 GUARD_OFF`, `395 CMP_BOUND`, `396 RETURN_DEL`, `396 CONST_SWAP`, `398 RETURN_DEL`, `398 CMP_BOUND`, `421`, `423`, `425`, `428`, `429 GUARD_OFF/CMP_BOUND`, `430`, `432`, `433`, `436`, `437`, `438`, `439`, `446`, `477 GUARD_OFF`, and every production `STMT_DEL`); the sole remaining production survivor (`tools/ci/gate.py:429 CONST_SWAP`: `if int(r.get("run_attempt", 2)) >= ATTEMPT_CAP:`) is equivalent because `ATTEMPT_CAP == 45` (`1 >= 45` matches `2 >= 45`).
- `python3 -I tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --cmd "python3 -I tools/ci/gate.py --self-test" --mutant "tools/ci/gate.py:392 GUARD_OFF" --mutant "tools/ci/gate.py:393 RETURN_DEL" --mutant "tools/ci/gate.py:395 GUARD_OFF" --mutant "tools/ci/gate.py:438 GUARD_OFF" --mutant "tools/ci/gate.py:439 CONST_SWAP" --mutant "tools/ci/gate.py:477 GUARD_OFF"`:
  - `PROOF tools/ci/gate.py:392 GUARD_OFF: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/gate.py:393 RETURN_DEL: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/gate.py:395 GUARD_OFF: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/gate.py:438 GUARD_OFF: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/gate.py:439 CONST_SWAP: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/ci/gate.py:477 GUARD_OFF: killed by tools/ci/gate.py, which the diff changed; green on the head and on an inert edit`
- `python3 -I tools/audit/seat/mutant_run.py --spec` and `--probe --diff origin/main...HEAD --spec` against `replay.controls()` (`tests/replay.py`):
  - `SURVIVED NULL`
  - `KILLED` and `PROOF` (green on the head and on an inert edit) for all 13 mutants: `M1_drop_bool_offenders`, `M2_drop_over_its_budget`, `M3_include_peak_kib`, `M4_drop_loop_cpu_ratio`, `M5_drop_short_doubling`, `M6_drop_memory_arm_check`, `M7_drop_COST_ARMS_SKIPPED`, `M8_drop_results_check`, `M9_drop_cycles_entities_check`, `M9b_drop_entities_only`, `M10_all_to_any`, `M11_drop_arm_fired_check`, and `M12_disable_cpu_spike_confirm`.

## Null control

- Unmodified `origin/main`: `tests/replay.py:grade_ran` failed immediately on a single transient `cpu_ratio` / `loop_cpu_ratio` spike; `tools/ci/gate.py:refresh` skipped completed runs whenever `gate` failed or non-required jobs concluded `"failure"`.
- `tests/replay.py` negative/null controls (`control:cycle_cost:cpu_spike_confirmation` in `replay.controls()`): clean passing fixtures (`calls == 0`, catching `bool(offenders)` deletion), persistent 2x `cpu_ratio` and `loop_cpu_ratio` regressions (`failures > 0`, `calls == 1`), `peak_kib` overruns, floor `"cannot see"` failures, functional `results` failures (`comfort`), zero `cycles` or `entities`, missing or unfired doubled arms (`cpu`, `memory`, `loop`), `short_doubling` (`injected_ratio = 0.5`), and `COST_ARMS_SKIPPED` with non-empty `hots` and `graded` (`calls == 0`).
- `tools/ci/gate.py --self-test` null controls (`180 checks, 0 failed`): `refresh` and `main --refresh` post zero `rerun-failed-jobs` requests when `run_attempt >= 2`, when a required check (`tests / fast`, `tests / browser`, `pr-contract / pr-contract`), `prelude`, `gate` alone, or fast shard (`instrument-self-tests`) fails, when `tests / browser` is skipped, when `budget-raise-gate` is `in_progress` or `cancelled`, when `budget-raise-gate` `started_at >= event_at`, when `head_sha` differs, when `event != "pull_request"`, on non-review `pull_request` events, or when `review_state` is missing, `None`, `""`, `"commented"`, `"changes_requested"`, or `action == "dismissed"`.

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
