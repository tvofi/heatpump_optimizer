Fix review: merge 7220c9c20f5c751bf27709b2cc88033c59ed50bc

bus-nonce: dcef5e22731f3d98d0cf2475f857d002
pending-ci: gate

Delta review of 458342e47fa1..7220c9c20f5c, limited to the one file resolved by hand. The signed verdict at 458342e4 (`probe/rev-4867-b0ea9d76`) carries for the rest.

## The resolution is right (`ev/delta.txt`)

- The merge joins 458342e4 and main 9e8d9ab5 (v11.0.6). Against git's own merge it differs only in `tests/golden/claimed_drift.txt`, and there only by the three conflict markers.
- The stamp emptied main's claim list. The resolution keeps this branch's two claims, `coord_dhw` and `coord_all_features`, under main's `claims-for: 11.0.6`, which equals `VERSION`. Neither fixture is also on the may-drift list.
- Both claims still describe this diff: its changes to those two fixtures are the same lines as at 458342e4, and no other golden capture moves.
- The other 28 files of the pull request carry the same changed lines before and after.

## Not run

- `env_drift.py --all` was not run here. The seat that made the merge reports rc 0 and no unclaimed drift over 57 scenarios.
- The gate, `tests/entities.py`, `tests/stress.py`, `tests/harness_headers.py` and the card tests. No cloud run exists on this tree. pending-ci: gate

## Findings

- Note: claim-comment-base: the comment above the two claims still names 27de281a29 as the base it was measured against. The claims themselves are right. Carry: dismissed: a comment that the next stamp removes
- Note: stress-ratio: carried from the last verdict, the whole-sweep ratio is over its budget on main's wave 1 code. Carry: dismissed: the speed follow-up is ordered in R12-SEAM-solver-dhw-legs
