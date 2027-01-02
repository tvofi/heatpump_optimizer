A forced-off order that would breach a floor now gives back only the run-up the breach needs (group R13-SEAM-PINS).

- **Release by run-up (#5166, #5457).** `manual_plan.release_for` frees the fewest forced-off steps before each stretch under its line with which the pump at full power keeps it, latest first. The old loop freed the whole off block.
- **Margins.** The walk assumes the house loses 15 % more than modelled, and a running pump runs on into a run-up that starts within an hour.
- **One owner of a pin.** `pinned_on`, `pinned_off` and `released_steps` in `manual_plan` are the only readers of a pin's value.

Closes #5166
Closes #5457

**What a home sees.** Under an off order that cannot be held safely, fewer slots are released and reported as released.

## Head

30185083e6121b7f974ceee2dee00add83ac1c1d: a792550547a6 joined with the approved solve record 393ba9020ca8, and one test-only repair on top. R13-SEAM-SOLVE-RECORD merges first.

The join used e3455b4659, the solve record's head these commits had already merged, as the merge base. Every file but `tests/structure_budgets.json` carries each side's added and removed lines unchanged. The budgets were summed and then re-recorded at the joined tree: `class_excess_loc` 13545, `functions_cc_over_15` 22, `module_excess_loc` 16289, each at or under both parents.

One repair: the stub of `sensor_trajectory` in `tests/features.py` returned 400 points for a 3-step result, so `features.py` stopped with a shape error, at a792550547a6 as at the join. The release call now has a stub of the result's length.

`entities`, `features` (6452), `doc_claims` (493) and `structure` pass at this head; `features_model` (1231), `features_dhw` (226) and `features_plan` (726) passed one commit earlier, which differs in `tests/features.py` only.

## Mutation proof

Each break is one edit at the head, run with `tests/manual_plan.py` (213 checks, all pass unbroken):

- `_RUN_UP_LOSS` set to 0.0: FAIL "the faster house keeps its floor through the coast and the run-up", FAIL "the house loses 15 % more where it loses heat, and no less where it gains"
- the run-on of a running pump set to 0: FAIL "a pump that runs now runs on into a run-up within reach, one that stands does not start for it", FAIL "an hour of quarters for a pump that runs, none for one that stands"

Killed mutants of the changed lines are pinned in `tests/mutation_ledger/`. The mutation table was not re-run on the joined tree.

## Null control

With the production code of 393ba9020ca8 and the tests of the head, `tests/manual_plan.py` stops at the import of `pinned_off`, so the new checks cannot be read there one by one. The harness `dev/audit/harnesses/r13_seam_pins.py` reports `moved_unpinned` for plans without an order; it was not re-run for this join.

## Figures

`none`

## Red checks

`none` known at this head. The red history of earlier pull requests was not read here.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
