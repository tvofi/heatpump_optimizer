R11-ARBITER-PLANT phase 2, by the approved design `45d7bfe4cc` (design/R11-ARBITER-PLANT). The freeze's copy guard (`dev/audit/harnesses/features_freeze.py`, condition 4) compared a seam statement to tests/features.py and tests/plants.py by `ast.dump` text, so a copy reading an import-bound name through another alias passed. `canonical` now spells every global a statement reads through an import as that import's origin, in each file by its own imports. An attribute read on such a name is joined to one dotted name. A name imported from tests/plants.py is its bare name. A name the seam script binds nowhere reads as the reference files spell it, which keeps the existing unbound-copy rule. Under that rule the base refuses `_dhw_ctx` and `_hsr_opt` in tests/features_plan.py, and both move to tests/plants.py. The release-span plant that R11-OWNER-FAULT-HOLD and R11-OUTSIDE-SELF-SETTING-PUMP read across spans moves too: 16 seeds plus their closure, `_r11ar_cycle`, so no later move of those spans has to copy it.

Process state of the guard defect (defect-root-cause.md): (c), the guard ran and passed on the copies it was written to refuse. The countermeasure is this diff's rule plus its generated import-form corpus in tests/entities.py.

The brief's carries, dispositioned by the design's section 0 at 5b5d86ff:

- Carry 0 (item 7fac3ada, the `_pa_`/`_r11ar_` plant to its own module): built. #3973 (`ce099b49a4`) made tests/plants.py, and this PR moves the release-span plant that arbiter tests read across spans.
- Carry 1 (item 788ffda3, R11-OWNER-FROST-HOLD's span to the surface seam script): built by #4007 (`379a761d54`); the span is in tests/features_surface.py.
- Carry 2 (item 76e9daca, the importable fixtures part B reads): built. The `_cp_`, `_mr_` and `_fb_` plants, `_PA_AUTO`, `_PaNS` and `_pa_entry` are in tests/plants.py since #3973; `FakeHass` is tests/harness.py's import. R11-SEAM-learners (#4009, `95e30c6d40`) binds `_SwCoord`/`_SwEntry` in tests/features_surface.py and made part B's move.

Alternatives (design section 4): a lint refusing aliases (two rules for one class; the alias is legal and only the copy is wrong); comparing by import-time identity (it would run the test scripts inside the freeze check, which reads ASTs only); leaving the regrown reads until a span moves (the copy then lands in the mover's PR, one CI round late).

## Head

`89f06c576cfb384bf482a24bbb0789ca1f9d221c`, merge base `5b5d86ff383a44e8cb40b7a95c56aad619d40c66` (origin/main at 2026-12-02, unchanged through the runs below).

## Mutation proof

Each mutant was applied to the head and the checks below went red; the tree was restored after each.

- `canonical` renames nothing (`reads = set()`): tests/entities.py `null control (copy, the resolution rule)`, `null control (copy, aliases)`, `null control (copy, the import forms)` FAIL; live check at base reads `[]`.
- the tests/plants.py bare-name case in `_origin_text` dropped: `null control (copy)`, `null control (copy, the resolution rule)`, `null control (copy, aliases)` FAIL.
- the attribute join in `_Origins.visit_Attribute` dropped: `null control (copy, the import forms)` FAIL (module-import against from-import pairs).
- the unbound-name spelling dropped (`spelling = {}`): `null control (copy)` FAIL (the planted `_PaCoord` unrefused).
- moved `_pa_enter_off` body in tests/plants.py, the restore hook dropped: R11-OWNER-FAULT-HOLD block, `Off ends the hold: entering Off under it writes the baseline row at the mode change, and Off's pass clears the latch` and `null control: with no fault the same mode change writes the baseline row` FAIL (62 ok, 2 FAIL; head 64 ok).
- moved `_r11ar_ok` predicate negated: R11-OUTSIDE-SELF-SETTING-PUMP block, 26 FAIL, among them `D16-s2-01: a tick at the step boundary re-cuts and writes the new step's frequency, ECL110 displace and valve target (with switch.hp)` (head 77 ok).

The guard mutants ran through the freeze section of tests/entities.py (`_FFZ_PLANTS` through the `tree_refusals` probe), loaded over the mutated guard. The plant mutants ran through `tools/audit/seat/features_block.py` with its `--emit-prelude` prelude.

## Null control

The merged guard (5b5d86ff) refuses nothing on any tree measured: the merge base, this head, #3907's head `7144d7884c`, and control A planted at this head (`r11_arbiter_plant_alias.py`, rows below). The canonical guard refuses exactly the alias copies there: two at the base, three at `7144d7884c`, one for control A, none at this head. Control B, the same def reading a name the seam binds by assignment, is not refused.

## Figures

- copy refusals by tree and guard: `python3 dev/audit/harnesses/r11_arbiter_plant_alias.py --at <tree> --guard <guard> [--plant-alias]`, run at 57272cf769 (the guard and the scripts it reads are unchanged since: `git diff 57272cf769 89f06c576cfb384bf482a24bbb0789ca1f9d221c --stat` names tests/entities.py, a comment, and tests/features_frozen_budgets.json):
  - tree 5b5d86ff38, guard 5b5d86ff38: copies=0
  - tree 5b5d86ff38, guard f0ef3c3481: copies=2 (`_dhw_ctx`, `_hsr_opt`)
  - tree f0ef3c3481, guard 5b5d86ff38: copies=0
  - tree f0ef3c3481, guard f0ef3c3481: copies=0
  - tree 7144d7884c, guard 5b5d86ff38: copies=0
  - tree 7144d7884c, guard f0ef3c3481: copies=3 (`_dhw_ctx`, `_hsr_opt`, `_t2_coord`)
  - control A at f0ef3c3481, guard 5b5d86ff38: copies=0
  - control A at f0ef3c3481, guard f0ef3c3481: copies=1 (`_t2_coord`)

  f0ef3c3481 is the commit that adds the harness. Its guard is the head's: `git diff f0ef3c3481 89f06c576cfb384bf482a24bbb0789ca1f9d221c -- dev/audit/harnesses/features_freeze.py` prints nothing.
- the guard's input domain: tests/entities.py `null control (copy, the import forms)`. It generates 32 pairs: 4 frozen-file spellings (from-import, from-import as, module import, module import as) × 4 seam spellings × same or other module. A def is a copy exactly at the 16 same-module pairs. Four edge rows cover a relative import at its own level and at another, a parameter shadowing the import, and a name both imported and assigned.
- the moved set: `PYTHONPATH=tests/hastub python3 plant_closure.py . --only seeds16.txt --list --json ext.json`, with plant_closure.py from `3a7469572f` (spike/). The seeds are the design's sixteen release-span names: `_R11AR_BASE _R11AR_FOUR _R11AR_IDS _R11AR_TUYA _pa_enter_off _pa_unload _r11ar_config _r11ar_coord _r11ar_drive _r11ar_hass _r11ar_key _r11ar_n _r11ar_ok _r11ar_settle _r11ar_states _r11ar_try`. Result: 17 statements (the seeds plus `_r11ar_cycle`), R3 stays 0, R6 stays 0, R5 kept 0.
- the cross-span re-derivation at the merge base: `cross_span.py . extall.json --seeds cs_seeds.txt` (`3a7469572f` spike/, over `plant_closure.py`'s full family run) prints 23 names read by another span of tests/features.py. Dispositions: the sixteen seeds are moved here. `_P8_CFG` is out of scope (design item p2-oos). `_dhw_planner`, `NOW`, `_cf_learn`, `_ss_flat`, `_HE_KEY` and `_HE_BOUNDS` belong to no family (statements the full family run pulls in); R0 leaves them. The merge base is the design's own measuring tree, 5b5d86ff, so nothing new joins the moves.
- full runs, base 5b5d86ff against head: tests/features.py has 6598 ok/FAIL lines, identical after masking hex addresses and worktree paths (`diff` of the masked lines, empty). That is `1 of 6461 FEATURE CHECKS FAILED` at both ends; the failure is `_bootstrap drops the package directory so datetime is stdlib`, which names the worktree path and also fails at base. tests/features_plan.py: 96 lines identical, ALL PASSED. tests/features_surface.py: 192 lines identical, ALL PASSED. Command: `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/<script>.py` in each worktree.
- tests/features.py `lines`: 106609 -> 106452 in tests/features_frozen_budgets.json (`wc -l tests/features.py`), down; the span list is unchanged. `features_freeze.py --record` would also drop R11-OWNER-FROST-HOLD's span id, which #4007 moved out and the manifest still lists; budget-raise-gate reads a dropped id of that FROZEN list as a raise (`budget_raise_gate.file_raises` on the edited manifest: `[]`).
- scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 6 script(s) run`: doc_claims, entities, features, features_plan, features_surface, harness_headers.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. tests/entities.py at the head: ALL 2851 ENTITY CHECKS PASSED; tests/doc_claims.py: ALL 449 checks PASSED; tests/harness_headers.py: ALL 112 PASSED. `tools/audit/archscore/score.py --diff 5b5d86ff38`: `Architecture score: dS +0.0000 NULL`.
- `tools/pr/ci_predict.py`: no closures, fast, governance or instrument red predicted. Before the repair it predicted UNDER-SCOPED `tests/golden.py` for tests/features_surface.py, a new read through tests/plants.py; that closure was re-recorded with `tests/derive_closures.sh --single tests/features_surface.py`.

## Red checks

- `governance / policy-docs`: inherited from main. Its machinery-ratchet target step refuses at origin/main `5b5d86ff38` itself, not from this diff: `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head 89f06c576c` prints `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)`, and main as its own candidate fails the same target (#4012's null control). #4012 re-anchors the target and clears it; this PR changes no ratchet input it could pay.

## Forward-carry

- p2-t2coord: #3907's `_t2_coord` in tests/features_plan.py is an alias copy of tests/plants.py's. With this guard, its head `7144d7884c` is refused on `_dhw_ctx`, `_hsr_opt` and `_t2_coord`. The repair is to import the three from tests/plants.py, where this PR puts the first two. Carry: R11-OUTSIDE-START-APPROACH
- p2-oos: the out-of-scope cross-span names (`_P8_CFG` and the families no roster group moves) stay until a group moves a span that reads them. Carry: dismissed: no roster group moves their readers
- p2-rederive: built in this PR (the 17-statement move above); no residue. Carry: dismissed: built here

## Friction

none
