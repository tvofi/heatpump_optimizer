Fix review: blocked ca3d7afbc651caed20b9ce8ee6d01361cb14429a class-open: axis raw-Store routes unenumerated (e.g. an import alias re-imported from a sibling module)
pending-ci: gate

Round 1 of the group seam-test-barriers. Handoff review with no pull request; measured at the handoff tip, which is the head the body names. Merge base d92805c868dc0cd558f0b95c643a9781fc9f41a7.

## What blocks

1. **class-open, #4562.** `tests/finite_boundary.py` `_boundary_sites` states its rule as "`Store` by any route", with "an alias by import or assignment", and the body repeats it. The issue's rule is every call whose callee resolves to Home Assistant's `Store` "through attribute, alias or subclass". `bound()` puts a subclass name in the package-wide `raw_classes`, but an alias only in its own file's `names`, so an alias used from another module is not listed.
   - Whole-script proof: `ledger.py` gets `from homeassistant.helpers.storage import Store as RawStore`; `fault_log.py` imports `RawStore` from it and constructs one. `tests/finite_boundary.py` prints `ALL 139 FINITE BOUNDARY CHECKS PASSED`, exit 0 (`ev/plant_store_alias.txt`). Control: the same alias imported and called in one module is refused (`ev/plant_store_bare.txt`; that run hit my 200 s limit after printing the refusal).
   - Every missed route found, from `ev/probes/store_probe.py` (`ev/store_probe_head.txt`): an import alias re-imported; an assignment alias re-imported; an assignment alias read off its module; a subclass of a re-imported alias; a class attribute; a `self` attribute; a tuple assignment; a conditional alias; a parameter default; `partial(Store, ...)`; `getattr(storage, "Store")`; a boolean expression as callee; a `Store` subclass outside `store.py` that takes a quarantine class's name.
   - No live instance exists: only `store.py` imports `homeassistant.helpers.storage`. So the finding's own suggested fix, refusing that import outside `store.py`, passes today's tree. It covers all of these routes that import `Store` or its module outside `store.py`, with less code than the alias fixpoint. It must also refuse reaching `Store` through `homeassistant.helpers` and re-importing `Store` from `store.py`. The alternative is to list alias names package-wide and state the rest as residue in the docstring and body.
   Carry: R12-SEAM-test-barriers

2. **mutation-vacuous: four arms this branch adds have no check.** Each was broken alone and its own check stayed green. The body reports one survivor, `_async_step_tail`, and none of these.
   - `tests/entities.py` `_r10_covering_lookups`: the `sum(1 for x in s if x <= now) - 1` arm.
   - `tests/entities.py` `_p2_registry`: `cycle_fns=fenced_cycle_fns` replaced by `None`. The new-fence plant sits in `_async_step_tail`, which `_P2_CYCLE` already lists, so the derived function list is never exercised.
   - `tests/features_cycle.py` `_r9p3_floor`: the two conditional-expression arms with the constant on the left (`E if 0.5 < E else 0.5` and its mirror).
   ADR-R12-013 gives each spelling a planted positive. Plant one for each, or drop the arm.
   Carry: R12-SEAM-test-barriers

3. **Merge conflict.** `git merge-tree --write-tree origin/main ca3d7afbc651caed20b9ce8ee6d01361cb14429a` exits 1 on `tests/features_frozen_budgets.json`: main now records `lines` 106190, this branch 106011, from 106224. It is not a claim file. Merge main and re-record from the merged `tests/features.py`.
   Carry: R12-SEAM-test-barriers

## Notes

Note: unbuilt-ids: the roster brief tells the body to name D3-s1-01, D3-s3-02, D3-s3-03, D3-s3-04, D3-s3-05 and D9-s3-03 as unbuilt, since their text is not on origin. The body names none of them.
Carry: R12-SEAM-test-barriers

Note: harness-port: A2 and B4 do not run as committed at the head; A2 does not run at the merge base either. I ported both myself (`ev/probes/A2.py`, `ev/probes/B4.py`): A2 needs a package name, B4 the census's new file. No plant or count was changed. These are the reviewer's ports, not the finder's files.
Carry: dismissed: disclosure only

## What holds

Finders' harnesses, merge base -> head (`ev/finder_harness_base.txt`, `ev/finder_harness_head.txt`, `ev/finder_harness_ported.txt`). Every figure below matches the body's.

| issue | merge base | head |
|---|---|---|
| #4550 | instances=1 | instances=0 |
| #4561 (port) | escaped_plants=4 | escaped_plants=0, control_flagged=1 |
| #4562 | escaped_spellings=3, null_raw=0 | escaped_spellings=0, null_raw=0 |
| #4566 | valve 0, follow 0, unlisted 3 | valve 1, follow 1, unlisted 0 |
| #4567 (port) | keyed=2 of 8 | keyed=7 of 8 |
| #4568 | gutted=0, base=0 | gutted=1, base=0 |
| #4572 | 76, plants 76 and 76 | 80, plants 81 and 81 |
| #4578 | in-function faults 0, null 0 | in-function faults 1, null 0 |

- Mutants: 31 of 36 killed (`ev/mutants_entities.txt`, `ev/mutants_finite_boundary.txt`, `ev/mutants_features_cycle.txt`). The five survivors are the four arms above and the disclosed `_async_step_tail`. The `tests/entities.py` ones ran through the reviewer's slicer (`ev/probes/slice.py`), which executes only the named check and its dependencies. The `tests/finite_boundary.py` ones ran on the lifted function.
- The `N-finally-return` count is earned: with the merge base's `mutation_proof.py` put back, the head's detector reads seams=1; with the fix, 0. Twelve JavaScript shapes of my own read as expected (`ev/js_probe.txt`).
- `tests/features_cycle.py`, `tests/class_ratchet.py` and `tests/finite_boundary.py` pass at the head. The features freeze and the structure ratchet hold.
- `thermal_model.py` parses to the same syntax tree at both ends, so no fixture can move. `env_drift.py --all` was not run for that reason. The conflict, freeze, structure and seam-count outputs are in `ev/tree_checks.txt`. No golden or claim file, `VERSION`, manifest or release-notes line is touched.
- No actuator write, card view or diagram is changed, so steps 16 and 17 do not apply.
- Not re-derived: the body's acorn comparison (one-off, outside the tree), its 38-script scope, its closure recording and its architecture score.
- `tests/entities.py` run whole at the head: `ALL 3261 ENTITY CHECKS PASSED`, exit 0 (`ev/entities.txt`).
