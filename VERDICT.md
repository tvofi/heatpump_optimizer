Fix review: merge 6366e0810626e43a2c7988b92b62f6ebaed06b18

bus-nonce: 4fdb7b283437109a770375416bb2afb0
pending-ci: gate

Delta review of 27de281a295b..6366e0810626, one merge of main b91f022a. This reviewer's signed merge verdict at 27de281a (`probe/rev-4853-a969a488`) is carried; only the merge was measured here.

## The merge (`ev/delta.txt`)

- The head's tree is exactly git's automatic merge of its two parents. Nothing was settled by hand.
- **`tests/golden/claimed_drift.txt`, the one file `review_carry.py` could not carry, is right.** 27de281a already held #4852's claim lines and extended six of them with this pull request's own drift. main has since gained the same #4852 lines and nothing newer. The head therefore keeps 27de281a's file: every claim of main's is in it, no fixture is claimed twice, and `claims-for` equals `VERSION`.
- The tool saw a conflict because the two parents have two merge bases, and it used the older one. On the newer base, fa69ae2f, the claim driver resolves without a conflict and gives the head's file byte for byte.
- `env_drift.py --claims-only` against main: rc 0. `tests/structure.py` at the head: rc 0.
- It merges with main 6d0241c5 without a conflict.

## Landing before #4851

- This branch holds every commit of #4851 but its two pin commits, fbebb2f2 and 6e853928. Those change only `tests/mutation_ledger/`, so no code, test or budget of #4851 is missing here.
- The cost is one mutation site: `sensor.py:1411`, a final `return None`, is unpinned at this head and pinned by fbebb2f2. No behaviour goes untested by it: without the line the function still returns None, and what kills the mutant is `tests/typing_ruler.py`.

## Not run

- Any other test script at this head, and the full gate. The cloud results named in the verdict at 27de281a are of earlier trees, not of this merge. pending-ci: gate

## Findings

- Note: one-unpinned-site: the mutation lane may be red on `sensor.py:1411` until #4851's pin lands. Taking the one ledger row from fbebb2f2 into this pull request would also clear it. Carry: #4851
- Note: merge-order: this branch holds #4842, so the two land together. #4852 is already on main. Carry: #4842
- Note: stress-ratio, from the verdict at 27de281a: the whole-sweep ratio in `tests/stress.py` read 70.89x to 72.77x against a budget of 68.54x on the cloud. As relayed by the coordinator, minor regressions go to a follow-up pull request (tvofi, 2026-12-23). Carry: dismissed: the speed follow-up is ordered in R12-SEAM-solver-dhw-legs
- Note: test-gap, from the earlier verdict: no check fails when `validate_scenario_input` reads the scenario source raw. Carry: dismissed: only damaged stored values are affected
- Note: rule-reach, from the earlier verdict: `configured_flow_min_lift_k` reads a stored 0 as 5 K. Carry: dismissed: unreachable value, unchanged from main
