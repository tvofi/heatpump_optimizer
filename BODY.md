Nine round-12 groups joined onto `origin/main` (`9b4f4fb45d4d`), covering simplification, emitter conductance, radiator floor-return limits, and hot-water learning edits.

Closes #4929
Closes #4930

Part of #4926

## What it holds

| item | reviewed sha | its body |
|---|---|---|
| R12-SIMPLIFY-P05 | `bee65f63dc8` | `handoff-body/r12-simplify-p05` at `3ba1dd71c3b8` |
| R12-SIMPLIFY-P12 | `6a2c63ed62e` | `handoff-body/r12-simplify-p12` at `28c5bcd39b30` |
| R12-SIMPLIFY-P16 | `8d5cf276192` | `handoff-body/r12-simplify-p16` at `f467d214809f` |
| R12-SIMPLIFY-P17 | `b65df290b4f` | `handoff-wip/r12-simplify-p17-body` at `a28158c7eeaa` |
| R12-CLASS-CLOSE-PRODUCT part 4 | `982f06e64c5` | `handoff-body/r12-class-close-product-p4` at `2ffdf06e8dec` |
| R12-LEARNED-EDITS-P1 | `05f751bbf42` | `handoff-body/r12-learned-edits-p1` at `ef5639b5c77b` |
| R12-SIMPLIFY-P03 | `fe7e676c978` | `handoff-body/r12-simplify-p03` at `6fc3c3ae589b` |
| R12-SIMPLIFY-P04 | `90ed9826294` | `handoff-body/r12-simplify-p04` at `df700d2c39b8` |
| R12-OWNER-EMITTER-CONDUCTANCE-P1 | `66f336f9936` | `handoff-body/r12-owner-emitter-conductance-p1` at `f45831c2128f` |

On top of the nine joins, `f651ce0a97d`, `288372e6d03`, and `471498b2c0c` refine card claims and unread-tank charge closure (`handoff-wip/r12-batch-h-prep`), `1c21543da08` extracts `duty_switch._fallback_charge` and re-records `tests/structure_budgets.json` (zero budget raises), `2dfa9503857` resolves the join blockers B1-B4 from the first review (`probe/pre-batch-h-1c21543d-local` at `82642ae36aca`), `02d536f4f3d` merges `origin/main` (`aa618b5ad146`), `baae033c6d5` drops the stale `StandbyCooling.load` survivor-triage file (`8cdfedb0`) and places the two B1 regression checks into the look-back admission span of `tests/features_model.py`, `3893be1c682` extracts `pvTextHits` in `tests/card.mjs` so `dev/audit/harnesses/r12_process_view_score.mjs` shares it, `b3c1a23cc556` merges `origin/main` (`5058e9d1086f`) and repairs the `661f09d7` CI reds, `8d3c2cd4d75` pre-stacks onto `#4947` (`9316177b8eb9`), and `f78b63c94102` merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) cleanly with zero conflicts (`ledger-merge` resolved `tests/closures.json` and `tests/closures_recorded/tests/{env_drift,stress}.py.json`).

## Head

`f78b63c94102955f594a1a37654a7e358fddb79b` is a clean two-parent merge of `origin/handoff/r12-batch-h-prestack-4947` (`8d3c2cd4d7527c53b1432c103c1c45521473f4c6`) and `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`). `git merge-tree --write-tree origin/main HEAD` succeeded cleanly (`29bec6cab1f54a1d177d2f067c15e853d5d55fcf`).

Previous head `b3c1a23cc55611a390d4aac5e107fdd7f5f3b9c3` had already repaired the `661f09d7` reds and passed independent delta review (`Fix review: merge b3c1a23cc556`, `probe/pre-pr4951-b3c1a23c-local` `693cab56a9fe`). Merging `9b4f4fb45d4d` incorporates `#4947`, `#4954`, `#4957`, and `#4960` with zero manual conflict edits; `tests/features_frozen_budgets.json` (`105525 -> 105522`) and all five changed keys in `tests/structure_budgets.json` remain strictly below `origin/main` (zero raises).

## Mutation proof

Each member group's mutation proof stands in its own body. At the join (`baae033c6d56d5258d2f9061843d42552a95cee9`, production code unchanged through `3893be1c682651a0623a5206f6c4b56ebc641ff4`):

- `tests/features_model.py` checks `slab_seed` radiator-loop mass derivation (`radiators derived on both of two floors`) and `StandbyCooling` superseded-rate reload (older zero-sample store yields to a new setting).
- `tests/features_actuation.py` pins the unread-probe guard (`duty_switch.py` with `unavailable` probe within and after a closed step).
- At `f78b63c94102955f594a1a37654a7e358fddb79b`, `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` reports 8 added unpinned sites (259 vs 254 at `9b4f4fb45d4dd7417371791391c03f9001b3b253`), listed under `## Unpinned sites`.

## Null control

Each member group's null control stands in its own body. At the join (`baae033c6d56d5258d2f9061843d42552a95cee9`), the two B1 checks in `tests/features_model.py` fail against the pre-fix 3-argument `_store_admitted` call on a frost-hold departure mark and an unavailable buffer-tank sensor.

## Figures

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (zero budget raises; `class_excess_loc` 15307 vs 15335, `coordinator_multiassigned_attrs` 87 vs 89, `max_class_loc` 6526 vs 6558, `module_excess_loc` 19595 vs 19661, `seam_cut_total` 397 vs 398 on `origin/main`; `tests/features_frozen_budgets.json` `lines` 105522 vs 105525).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED`.
- `python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d` (8 added unpinned site(s) listed under `## Unpinned sites`).

## Red checks

- `tests / mutation` at `f78b63c94102`: refused on 8 added unpinned site(s) listed under `## Unpinned sites` (259 unpinned vs 254 at `9b4f4fb45d4dd7417371791391c03f9001b3b253`); `mutation-autofix` pins killed sites after the push. Cheaper detector: `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` (also predicted statically by `python3 tools/pr/ci_predict.py`).
- `tests / replay` at `b3c1a23cc556` (run `52108131570`, job `161201046799`): failed 2 of 233 replay checks on `cycle_cost` (`install-away.json`: `cpu_ratio` 1245 vs 1065, `loop_cpu_ratio` 0.4004 vs 0.2503; `synthetic-dhw-only.json`: `cpu_ratio` 3.224 vs 2.708, `loop_cpu_ratio` 0.3081 vs 0.1838). `tests/replay.py` in this diff only replaces `return None` with `return EndedTask()` for `restore_session`. No cheaper detector than running `tests/replay.py` on the runner CPU rulers.
- `tests / nightly-status` at `b3c1a23cc556` (run `52108131570`, job `161201045775`): unrequired check reflecting scheduled nightly run `52033890447` (`aa618b5`, `2026-12-27T00:49:32+00:00`), where `slow` failed (job `160887363455`). Outside this PR; requires fixing the nightly lane and running `gh workflow run nightly.yml --ref main`.
- `code-scanning alert 89 (py/redos)`: pre-existing open CodeQL alert on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES`, untouched by this PR). No cheaper local detector than CodeQL `py/redos` analysis.
- `code-scanning alert 90 (py/redos)`: pre-existing open CodeQL alert on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES`, untouched by this PR). No cheaper local detector than CodeQL `py/redos` analysis.
- `arch-score / arch-score` at `661f09d7`: fixed at `b3c1a23cc556` (inlined `_VALVE_OUTLET_SELECT`, extracted `splits(pick)` in `heatpump-optimizer-card.js`). Cheaper detector: `python3 tools/audit/archscore/gate.py --base origin/main`.
- `governance / instrument-self-tests` at `661f09d7`: fixed at `b3c1a23cc556` (`enumerate.py --self-test` 180/180 PASS). Cheaper detector: `python3 tools/audit/enumerate.py --self-test`.
- `tests / fast (3.14, 1/4)` and `tests / fast (3.14, 4/4)` at `661f09d7`: fixed at `b3c1a23cc556` (`features_frozen_budgets.json`, `docs/configuration.md`, and `store_schema.py` merge). Cheaper detector: `python3 tests/structure.py` and `python3 tests/doc_claims.py`.
- `tests / replay` at `661f09d7`: fixed at `b3c1a23cc556` (stale `tests/features_model.py` import after `store_schema.py` split). Cheaper detector: `python3 tests/debug_collect.py`.
- `pr-contract / pr-contract` at `661f09d7`: answered in `## Red checks` at `b3c1a23cc556` and here. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body`.
- `gate` at `661f09d7`: aggregate gate failed solely due to the required checks listed above. No cheaper detector than the constituent checks above.

## Unpinned sites

- custom_components/heatpump_optimizer/fuse_advisor.py:24 GUARD_OFF: if due is None: — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/fuse_advisor.py:27 BOOLOP: return utc_elapsed_seconds(due, now) > 0 and (advice.get("month") == mon — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/fuse_advisor.py:27 CMP_BOUND: return utc_elapsed_seconds(due, now) > 0 and (advice.get("month") == mon — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/fuse_advisor.py:27 RETURN_DEL: return utc_elapsed_seconds(due, now) > 0 and (advice.get("month") == mon — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/fuse_advisor.py:79 GUARD_OFF: if advice_stands(self.verdict, self.due, ask.now, self.failed_in) or (tu — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/fuse_advisor.py:91 GUARD_OFF: if "candidate_kw" not in self.verdict: — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/solve_gate.py:292 BOOLOP: if gate.unplanned is not None and (extras or mode not in SOLVING_MODES): — pending pin or mutation-autofix
- custom_components/heatpump_optimizer/solve_gate.py:292 GUARD_OFF: if gate.unplanned is not None and (extras or mode not in SOLVING_MODES): — pending pin or mutation-autofix

## Forward-carry

`none`

## Friction

`none`

## Approval

No policy file changes. Pending the approving review of `@tvofi` for the code-owned files in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
