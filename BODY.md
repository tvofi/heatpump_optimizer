Batch N joins two independently reviewed (`Fix review: merge`, 0 blockers) production heads onto `origin/main` at `9b4f4fb45d4dd7417371791391c03f9001b3b253`.

Code: d6800d4a3ca8d03886a98835b93250098b33c3eb

Included groups:

| group | reviewed head | verdict | merged by |
|---|---|---|---|
| `R12-SIMPLIFY-P16` (r2) | `0177d5dac97ac92ea8e0ac6414ded6e9ef10e0ee` | `Fix review: merge` (0 blockers) | `5311bb9676` |
| `R12-OWNER-LEARNED-EDITS` | `c933d1ed11af7d19d9fa02c03f1c772567c0d284` | `Fix review: merge` (0 blockers) | `d6800d4a3c` |

Conflict resolution on `R12-SIMPLIFY-P16`:

- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` and `tests/card.mjs`: takes `c365a1f758` (single `IDLE_SUB_LINE` and `ADVISOR_OPT_IN` tables, drops the null-root guard on `attachScenarioToggle`) and preserves `origin/main`'s `|| degreeWaitRow(host.plan)` condition in `advisorInboxHtml`.
- `fuse_advisor_due` commits (`0df7d59cf4`, `16e47e4d0d`, `b759d8eb0d`, `0177d5dac9`): resolved to `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) across `coordinator.py`, `fuse_advisor.py`, `store_schema.py`, `tests/features.py`, `tests/features_cycle.py`, `tests/finite_boundary.py`, `tests/solve_state.py`, `tests/structure_budgets.json`, `dev/audit/harnesses/r10_advisor_steady_bracket.py`, `dev/audit/harnesses/r10_advisor_steady_carrier.py`, and the `fuse_advisor.py` / `coordinator.py` mutation ledger pins introduced by those commits. PR `#4947` already removed `RETRY = timedelta(days=6)` on `origin/main` and replaced it with `advice_stands`, `fuse_advice`, `solve_gate.Turn`, and keeping `error` beside the held verdict (pinned by `tests/features_plan.py`, `tests/entities.py`, and `tests/mutation_ledger/killed_by/fuse_advisor.py/*`).

`R12-OWNER-LEARNED-EDITS` (`c933d1ed11af7d19d9fa02c03f1c772567c0d284`) merged cleanly with zero conflicts.

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, and `tests/structure_budgets.json` are byte-identical to `9b4f4fb45d4dd7417371791391c03f9001b3b253` (zero budget raises and zero budget changes).

Note on base branch movement: `origin/main` moved to `0e3e1740ef6ed58f5418322dc091dc8d2911876d` (PR `#4969`, delivery rows) while verification ran on `9b4f4fb45d4dd7417371791391c03f9001b3b253`. `git merge-tree --write-tree 0e3e1740ef6ed58f5418322dc091dc8d2911876d d6800d4a3ca8d03886a98835b93250098b33c3eb` exits 0 with zero conflicts (`fd451b9909722fd014d5fd02a3e8c0049aaca057`).

## Head

`d6800d4a3ca8d03886a98835b93250098b33c3eb`

## Mutation proof

Each included group carries its own reviewed mutation proof at the reviewed SHA above. Verification checks run on the joined tree `d6800d4a3ca8d03886a98835b93250098b33c3eb` against base `9b4f4fb45d4dd7417371791391c03f9001b3b253`:

- `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (exit 0; `name_kept_members 34 <= 34`, `inherited_excess_loc 765 <= 765`, `max_class_loc 6558 <= 6558`, `module_excess_loc 19661 <= 19661`).
- `python3 -I tests/closure.py no-copies`: passed (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED` (exit 0).
- `python3 -I tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (exit 0).
- `node tests/md_tables.mjs docs/configuration.md`: 0 defects (exit 0).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: 0 refused (exit 0).
- `python3 -I tools/pr/ci_predict.py --base origin/main`: exit 0; no closures, fast, governance or instrument red predicted against `9b4f4fb45d4d`; 6 added unpinned sites listed under `## Unpinned sites`.
- `python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0`: exit 1, 0 stale pins, 260 unpinned site(s) vs 254 at `9b4f4fb45d4dd7417371791391c03f9001b3b253` (6 added, listed under `## Unpinned sites`).
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py`: exit 0.
- `node --check custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: exit 0; targeted node check on `IDLE_SUB_LINE`, `IDLE_SUB_ORDER`, `IDLE_FAMILY`, `ADVISOR_OPT_IN`, and `advisorInboxHtml` (including `degreeWaitRow`) passed.

## Null control

The base commit `9b4f4fb45d4dd7417371791391c03f9001b3b253` contains neither `c365a1f758` nor `R12-OWNER-LEARNED-EDITS` (`c933d1ed11af7d19d9fa02c03f1c772567c0d284`). On `origin/main`, `advisorInboxHtml` reads the separate `ADVISOR_OPT_IN` list, `ADVISOR_OPT_IN_STEP` map, and `optInProgress` function, and `dhw_learning.py` lacks `StandbyCooling.superseded` and `cooling_configured`. Each included group carries its own reviewed null control.

## Unpinned sites

All 6 added unpinned site(s) reported by `python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0` at `d6800d4a3ca8d03886a98835b93250098b33c3eb` against `9b4f4fb45d4dd7417371791391c03f9001b3b253` (0 stale pins; all 6 from `R12-OWNER-LEARNED-EDITS`, shifted +1 line on `9b4f4fb45d4d`; `mutation-autofix` pins killed sites after the push):

- `custom_components/heatpump_optimizer/dhw_learning.py:275 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:294 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:294 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:302 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:564 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:564 GUARD_OFF`: left to `mutation-autofix`

## Figures

`none`

## Red checks

- `tests / mutation` at `d6800d4a3ca8d03886a98835b93250098b33c3eb`: expected red on the 6 added unpinned site(s) listed under `## Unpinned sites` (0 stale pins); `mutation-autofix` pins killed sites after the push. The cheaper detector is `python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0`, run offline before the push; the standing cost is one inventory scan over the changed files.
- `code-scanning alert 89 (py/redos)`: pre-existing on `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) at `dev/audit/harnesses/mutant_guard.py:193` (untouched by Batch N).
- `code-scanning alert 90 (py/redos)`: pre-existing on `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) at `dev/audit/harnesses/mutant_guard.py:193` (untouched by Batch N).
- `node tests/card.mjs` at `d6800d4a3ca8d03886a98835b93250098b33c3eb`: killed (exit 137) under concurrent host memory pressure near the end of the suite (after `plan_view.py` passed and through the admin/tab/census checks); `node --check` and targeted checks on the resolved `advisorInboxHtml` / `ADVISOR_OPT_IN` / `IDLE_SUB_LINE` functions passed, and CI runs the full `tests/card.mjs`.

## Forward-carry

`none`

## Approval

`n/a: no policy file is changed.`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
