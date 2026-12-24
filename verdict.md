Fix review: merge 060eeb51f211f38ce34d8a7bf873e29479023dd3

pending-ci: gate

Sixth review of this change, a delta. It answers the block at 190613f1 (`probe/pre-4854-190613f1`, another review seat's), which found no defect in the code. #4854 itself is not to be merged; this head becomes a new pull request.

## The block is resolved

- The block was the history: the old head descended from #4871 and #4859 without their code. This head is eight commits on main f9d635d9. None of bd5117ce, 190613f1, da7d20be or ae205e49 is an ancestor of it, and neither is the head of any open pull request (`ev/ancestry.txt`).

## The delta

- The pull request's own changed lines, da7d20be..ae205e49 against f9d635d9..060eeb51, compared per file (`ev/own_diff.txt`): 79 files the same, 4 differ, and no production file is among the four.
  - `tests/features_actuation.py`: one blank line.
  - `tests/structure_budgets.json`: the same falls from main's new values. Nothing is raised.
  - `dev/programme/delivery/4854.md`: left out, as it should be.
  - `dev/audit/config/scopes.json`: new. The D5 seat s10 takes `tools/release/**` from s2.
- I also read the production diff whole and found nothing the earlier rounds had not settled.
- It merges with main d46b45d3 without a conflict. Main's only changes under `custom_components/` since f9d635d9 are version strings.

## Run on the merge with main d46b45d3

- `check_scopes.py`: rc 0, with D5 s2 at 4352 units, the body's figure.
- `tests/features_actuation.py` 227 of 227, `tests/features_cycle.py` 9 of 9, the `product_reads.py` self-test 634 arms, `closure.py no-copies`: pass.
- `tests/features_model.py`: 368 of 369. The one failure is its physics subprocess, on "flat-price 1z valved (carnot=True)". `tests/physics_metamorphic.py` on main alone fails here on the same check with the same figures, so on this machine it is not this change. The author reports the script green on Linux. pending-ci: gate

## Not run

- `tests/features_plan.py`, `tests/entities.py`, `tests/stress.py`, the mutation proofs, the finders' harnesses, the golden drift run and the architecture score. The production lines they measure are those the earlier rounds measured. pending-ci: gate

## Findings

- Note: merge-order: this head and `handoff/r12-seam-test-barriers-r2` (972eba5a) break each other. They conflict in `tests/features_cycle.py`. With that aside, that branch's check "each P2 fact fails on a new sibling" fails on the merged tree, because two of its plants look for lines of `_actuate_plan` and `_async_step_tail` that this change rewrites (`ev/with_test_barriers.txt`). Each is green alone. Whichever lands second must re-anchor those plants. Carry: R12-SEAM-test-barriers
- Note: the earlier rounds' open notes stand as they were: the `P11` counter's blind spot, the unpinned `held.step_cut` stamp, and dS -0.0057, which the body discloses. Carry: dismissed: already dispositioned in the earlier rounds, on unchanged lines
