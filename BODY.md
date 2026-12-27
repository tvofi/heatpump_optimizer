Nine round-12 groups joined onto `origin/main` (`aa618b5ad146`), covering simplification, emitter conductance, radiator floor-return limits, and hot-water learning edits.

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

On top of the nine joins, `f651ce0a97d`, `288372e6d03`, and `471498b2c0c` refine card claims and unread-tank charge closure (`handoff-wip/r12-batch-h-prep`), `1c21543da08` extracts `duty_switch._fallback_charge` and re-records `tests/structure_budgets.json` (zero budget raises; five budgets lower than `origin/main`), `2dfa9503857` resolves the join blockers B1-B4 from the first review (`probe/pre-batch-h-1c21543d-local` at `82642ae36aca`), `02d536f4f3d` merges `origin/main` (`aa618b5ad146`), `baae033c6d5` drops the stale `StandbyCooling.load` survivor-triage file (`8cdfedb0`) and places the two B1 regression checks into the look-back admission span of `tests/features_model.py` (`features_freeze.py --check` holds with zero refusals), and `3893be1c682` extracts `pvTextHits` in `tests/card.mjs` so `dev/audit/harnesses/r12_process_view_score.mjs` shares it instead of duplicating the five SVG `<text>` regexes.

## Head

`3893be1c682651a0623a5206f6c4b56ebc641ff4`

Prior batch join reviewed at `baae033c6d56d5258d2f9061843d42552a95cee9`: `probe/pre-batch-h-baae033c-local` at `b0507b39e0f3` (`Fix review: merge baae033c6d56d5258d2f9061843d42552a95cee9`).

## Mutation proof

Each member group's mutation proof stands in its own body. At `3893be1c682651a0623a5206f6c4b56ebc641ff4` (production code unchanged from `baae033c6d56d5258d2f9061843d42552a95cee9`):

- `tests/features_model.py` checks `slab_seed` radiator-loop mass derivation (`radiators derived on both of two floors`) and `StandbyCooling` superseded-rate reload (older zero-sample store yields to a new setting).
- `tests/features_actuation.py` pins the unread-probe guard (`duty_switch.py` with `unavailable` probe within and after a closed step).
- `python3 tests/mutation_table.py --base origin/main --max 0` reports zero `completeness_problems` and 30 added unpinned sites (289 vs 262 at `aa618b5ad146`), listed under `## Unpinned sites` for CI `mutation-autofix`.

## Null control

Each member group's null control stands in its own body. At the join (`baae033c6d56d5258d2f9061843d42552a95cee9`), the two B1 checks in `tests/features_model.py` fail against the pre-fix 3-argument `_store_admitted` call on a frost-hold departure mark and an unavailable buffer-tank sensor.

## Figures

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (zero budget raises; `class_excess_loc` 15372 vs 15400, `coordinator_multiassigned_attrs` 87 vs 89, `max_class_loc` 6594 vs 6626, `module_excess_loc` 19655 vs 19720, `seam_cut_total` 399 vs 400).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.

## Red checks

- `tests / mutation` at 3893be1c6826: red by construction on the 30 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. Cheaper detector: `python3 tests/mutation_table.py --base origin/main --max 0` (run at handoff; exits 1 until `mutation-autofix` pins the 30 added sites in CI).

## Unpinned sites

- custom_components/heatpump_optimizer/dhw_learning.py:274 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_learning.py:293 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_learning.py:293 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_learning.py:301 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_learning.py:563 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/dhw_learning.py:563 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/duty_switch.py:861 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/duty_switch.py:862 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/duty_switch.py:863 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/presets.py:177 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/presets.py:182 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/presets.py:182 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/presets.py:231 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:60 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:63 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:64 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:69 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:74 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:74 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:100 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:102 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:104 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:115 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:117 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:127 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:127 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:141 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:142 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:152 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/slab_seed.py:152 RETURN_DEL: pinned by mutation-autofix

## Forward-carry

`none`

## Friction

`none`

## Approval

No policy file changes. Pending the approving review of `@tvofi` for the code-owned files in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
