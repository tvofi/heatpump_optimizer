Fix review: merge d8fb904b53e4bcf33e60e0b6cc3f14d9cf5ecd76
bus-nonce: 157b244fb83fe2acd2d81cf7a78e5063

Round: 5 (r5 delta `d09a894e4c..d8fb904b53`, authored commit `78f064cbb93443c120c8d8b36bb7830365a3b050`).

RESULT features_actuation: PASS (ALL 651 FEATURE CHECKS (ACTUATION SEAM) PASSED, rc=0)
RESULT mutation_table_changed_max0: PASS (247 unpinned of 11827, 247 at ratchet base 4b559714ef6e; MUTATION TABLE PASSED (empty pool), rc=0)
RESULT pump_arbiter_1875_equiv: PASS (9/9 boundary cases identical; _covering_step enforces 0 <= i < len(power_schedule or ()))
RESULT targeted_mutants_900_935: PASS (baseline + null_comment 13/13 pass; all 4 CMP_BOUND/CLAMP_DROP sites killed rc=1, 1/13 failed each)
RESULT m6_feedback_checks: PASS (11/11 ALL_CHECKS_PASSED at head; fails on baseline d8f38327b872 with TypeError)
RESULT structure_freeze_closure: PASS (FEATURES FREEZE: HOLDS, closure no-copies ok, STRUCTURE RATCHET PASSED, module_excess_loc 19640 <= 19640)
RESULT claims_only: PASS (claims hygiene: origin/main ok)
RESULT version_files: PASS (VERSION, manifest.json, RELEASE_NOTES.md untouched)
RESULT merge_tree: PASS (clean merge tree dbb31fe8e4a2bdab20ac658a4323f10bd765d89a, exit 0)

## Findings & verification
- `pump_arbiter.py:1875`: `s = None if i is None else finite_float(inp.plan.power_schedule[i])` is semantically exact. `i = _covering_step(inp, now)` returns `None` when `plan_step_index` returns `None` (including `bisect_right - 1 < 0`) or `i >= len(inp.plan.power_schedule or ())`. `duty_switch.heating_level_kw` and `_plan_legs` do not mutate `power_schedule`. Verified exhaustively across 9 edge cases (`ev/equiv_1875.txt`).
- `pump_arbiter.py:900` (`_feedback_running.CMP_BOUND.7f9aed6d`) and `pump_arbiter.py:935` (`_learn_offset.CLAMP_DROP.6724855a`): verified independently against an isolated copy of `custom_components/heatpump_optimizer` (import path asserted, `null_comment` control passed 13/13):
  - `wanted * sent > 0` -> `>= 0` killed by check #10 (`o_unav`: `ask_k` became `1.0`, expected `0.0`).
  - `level >= _heating_floor_c(inp)[0]` -> `>` killed by check #12 (exact floor `25.01`: `ask_k` became `0.0`, expected `1.0`).
  - dropping outer `min(..., FEEDBACK_DOWN_K)` killed by check #9 (`cap_step`: `0.6`, expected `0.18`).
  - dropping inner `max(ask, -FEEDBACK_DOWN_K)` killed by check #12 (`-0.6`, expected `-0.18`).
- Full three-dot diff (`4b559714ef6e...d8fb904b53e4`, 103 files, +1030/-557) compared against approved `spike.patch` from `a4d4a60e5027`. Only three semantic/structural departures, all sound: `_level_rule`/`_step_order` helpers in `duty_switch.py`; `_feedback_stopped`/`_feedback_running` split with `low_lim` clamp preserving `I3`; and `:1875` redundant guard removal.
- `tests/entities.py`: `('pump_arbiter.py', '_learn_offset')` registered as `non_parameter` (in-memory, never persisted, reads no meter).
- `tests/features_frozen_budgets.json`: `lines` lowered `105525 -> 105357`. `tests/structure_budgets.json`: `module_excess_loc` lowered `19661 -> 19640`. No raises.
- `docs/configuration.md`, `strings.json`, `translations/*.json`, and `tests/doc_claims.py` match the implemented constants and law.
- Refusals/holds release check (`fix-review.md` step 16): stopped lift clamp releases to `base` after `FEEDBACK_START_HOLD` (5 min); running loop exits to `base` when `base`, `level`, or `power` is `None` or `aim >= top`.
- Contract check (`fix-review.md` preamble): `git diff 4b559714ef6e...origin/main -- dev/governance/roles/` is empty.

## Notes (non-blocking under C5)
Note: round-recut: this is round 5; per fix-review.md line 130 a re-cut is owed from round 4 onward. Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: ci-pending: at review time `tests / coverage` was still `in_progress` (started 2026-12-28T14:11:08Z) and `governance / instrument-self-tests` was `cancelled` after 45m12s at step 143 (`Show the pre-PR self-check refusing its own fixtures`, runner timeout). All other active lanes succeeded (`tests / fast (3.14, 1..4/4)`, `tests / mutation`, `tests / typing`, `tests / browser`, `tests / closures`, `tests / closure-scope`, `tests / arch-instrument`, `tests / briefs`, `arch-score`, `budget-raise-gate`, `codeql / Analyze (*)`, `governance / env-matrix`, `governance / policy-docs`, `governance / wave-script`, `hassfest`, `validate-hacs`, `prelude`). Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: root-cause-unrecorded: cancelled `governance / instrument-self-tests` hit runner timeout at step 143 (unrelated to the 4-file r5 delta); rerun before merge per C8. Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: ci-mutation-partial: CI `tests / mutation` confirmed `247 == 247` unpinned sites and passed `0 survivor(s) of 1 evaluated` (partial: 5 not started for budget); independent isolated checks covered `:900`, `:935`, and `:1875`. Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: env-drift-all-timeout: local `tests/env_drift.py --all origin/main` timed out (rc=-1) while competing with concurrent local test runs; `tests/env_drift.py --claims-only origin/main` passed (`claims hygiene: origin/main ok`) and CI `tests / fast (3.14, 1..4/4)` all passed. Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: naming-nit: local variable `minutes` in `pump_arbiter.py:932` holds seconds (`utc_elapsed_seconds` capped at `FEEDBACK_WINDOW.total_seconds()`); denominator is `FEEDBACK_START_HOLD.total_seconds()`, so arithmetic is exact. Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: stale-body: `## Red checks` retains prior-head notes from `6f8fbafa1082` (`de.json` fixed in `1c75b6f5`, unpinned sites cleared in `78f064cb`). Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: review-approval-carry: owner approval on PR #4972 stands at `6f8fbafa1082`; r5 head is `d8fb904b53e4bcf33e60e0b6cc3f14d9cf5ecd76`. Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
Note: forward-carry: `dev/programme/delivery/4972.md` present; `#4654` closed by PR, `#4747` and `#4405` remain open. Carry: dismissed: resolved at merge (GH 52310016185 green + probe/ci-4972-d8fb904b PASS)
