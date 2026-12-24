Fix review: merge 8e1795104768618069658ebffff850734c8583b6
pending-ci: gate

Delta review of #4871. The previous verdict (probe/pre-4871-7f5b19fa) names 7f5b19fa51, which merged the batch below (0cef5d1fad) into the PR head bf91b888b9. This head merges origin/main 957fc661c1 into the same bf91b888b9, and 0cef5d1fad is an ancestor of that main. So 7f5b19fa51 is not an ancestor of this head; the two are compared by their own patches. No block on code, tests or harness.

## The delta

RESULT own patch, 7f5b19fa51 against 0cef5d1fad and this head against 957fc661c1: the same added and removed lines, except the offsets in `tests/structure_budgets.json` and the place of one line of main's in `claimed_drift.txt`. The same holds against bf91b888b9's own patch, `recorded_at` aside.
RESULT hand resolutions (`git show --remerge-diff`): one, in `ThermalParameters.from_config`. The PR's `valve_write_configured` line is kept above main's three `parsed.*` lines, which are main's bytes. The three raw reads they replace were not the PR's. Correct.
RESULT budgets, every `*_budgets.json` key read at merge base, PR parent, main and head: none is above both parents, and none is above main. `class_excess_loc` 16363 / 16304 / 16326 -> 16267, `module_excess_loc` 21513 / 21486 / 21469 -> 21442, `in_function_copies` 10 / 8 / 10 -> 8. `tests/structure.py` passes at them.
RESULT `VERSION`, the manifest version and the notes are untouched against main. `git merge-tree` against origin/main 9e8d9ab5f8 exits 0, with the two merge drivers resolving `claimed_drift.txt` and `structure_budgets.json`.

## The AVX-512 item

RESULT `env_drift.py --all 957fc661c1`, 57 scenarios. Haswell: no unclaimed drift, no stale fixture, the six claimed fixtures move, 13 may-drift fixtures move. SkylakeX: red on exactly `capacity_tariff` (594 leaves) and `valve_storage_small_tank` (819 leaves).

The body's note says this and takes no option: no `may-drift` entry, no name claim. That is accurate. It loosens no guard, and the choice stays with the owner.

## Mutation proof at this head

- The body's two, by its own command: `optimizer.py:3914` and `:3896` LINE_REVERT, both killed; green on the head and on an inert edit (`ev/proof.txt`).
- Mine on the hand-merged line: the flag line removed, the flag always true, and the gate dropped are each killed by the #4586 check. Four more (both ceiling linear terms, the memo, the received draw) are killed; the null is green (`ev/mutants.txt`). Run on the R12 block through the previous review's adapted runner, a reviewer's instrument.
- `ci_predict.py` lists 11 unpinned sites, the 11 of the body, and no other red.

## Settled since the previous verdict

- The flat-price oracle, passed before under Haswell only: 31 of 31 under Haswell, SkylakeX and Nehalem, and `--verify-perturbations` detects 5 of 5.
- Architecture score against main: dS +1.7199, `duplication_copies` 7 -> 6, as the body says.

## Findings, none blocking

- The kept line reads `mixing_valve_write_entity` raw beside main's `parsed.*` reads. The previous verdict sent this to #4710, which has since closed with #4853, so that destination is dead. Fifteen stored values (absent, null, blank, spaces, text, numbers, booleans, lists) give the same answer raw and through `EntryConfig`, so nothing misbehaves. `bool(parsed.mixing_valve_write_entity)` is the one-parser form. Carry: #4735
- Three parts of the memo's key (the descent's name, the starts, the combi flux) are held by no check of `tests/features_plan.py`. Carried over from the previous verdict; that code is unchanged and was not measured again. Carry: #4590
- The hot-water day `one|summer_negative|shoulder` got further from its best plan. Carried over, code unchanged. Carry: dismissed: claimed in `_CERT_CLAIMS` with its refusal
- Under SkylakeX the drift step is red on the two fixtures above, so a gate on an AVX-512 runner fails there. Carry: dismissed: disclosed in the body as the owner's open question
- Note: stale-figure: the body gives `tests/features_model.py` 333 of 333 "on this head"; it runs 348 here, all green. Carry: dismissed: body figure only, the script passes

## Carry destinations

- `carry-4451.json`, `carry-4590.json` and `carry-4658.json` are in the diff, each with its control, null control and remeasure. #4451, #4590 and #4658 are open, and the body closes none of them.
- #4735 is open and is the round-12 class of two parsers of one concept.
- The body's remaining forward-carries are dismissals that name the round-12 plan or roster. The roster is not on main, so I did not open those entries.

## Runs on this head

One BLAS thread, Haswell unless named.

- `tests/structure.py`: STRUCTURE RATCHET PASSED (rc=0)
- `tests/features_model.py`: ALL 348 FEATURE CHECKS (MODEL SEAM) PASSED (rc=0)
- `tests/config_flow_steps.py`: ALL 1041 checks PASSED (rc=0)
- `tests/typing_ruler.py`: ALL 12 typing-ruler source checks PASSED (rc=0)
- `tests/guard_pins.py`: ALL 636 GUARD PIN CHECKS PASSED (rc=0)
- `tests/finite_boundary.py`: ALL 140 FINITE BOUNDARY CHECKS PASSED (rc=0)
- `tests/physics_metamorphic.py`: ALL 31 PHYSICS METAMORPHIC ORACLES PASSED (rc=0)
- `tests/class_ratchet.py`: RESULT classes=18 controls_run=15 void=2 failed=0 (rc=0)
- `tests/features_actuation.py`: ALL 208 FEATURE CHECKS (ACTUATION SEAM) PASSED (rc=0)
- `tests/features_plan.py`: ALL 372 FEATURE CHECKS (PLAN SEAM) PASSED (rc=0)
- `tests/optimality.py`: ALL 112 OPTIMALITY CHECKS PASSED (rc=0)
- `tests/entities.py`: ALL 3291 ENTITY CHECKS PASSED (rc=0)

## Not settled

- pending-ci: gate. No check run existed on this head when read. `tests/features.py`, `tests/backtest.py` and the mutation table were left to CI.
- The finders' harnesses were not run again: the production patch is line for line the one the previous verdict measured.
