Round 13's start evaluation (decision 0018 section 6), the first of the four conditions for the finders. It grades round 12's closeout, v12.0.0, and carries the independent review's approval and the owner's 18 rulings. This branch also joins `main` and records the three evaluation scripts among the inert reads of the two gate scripts that open them.

What the evaluation says:

- Terms: six read (regret, operation, generality, product_green, first_pass, lead_time), seven unread (unowned, escapes, injected, coverage, unexamined, closure_slip, tokens_per_change).
- Objects: 233, of which 220 keep, 13 change, 0 remove.
- Cards: 17 accepted, 1 rejected (E13-PRODUCT-GREEN); none holds all finders.

`dev/audit/yardstick/round13/EVALUATION.json` is unchanged from the handoff head e5585be6e2870310ddb5bb2bf8202137093d48e6, and the reviewed commit 39df9e3498359090889f76c38d31ca8b4080880b is an ancestor of this head.

## Head

33e2da68713ca20c1ddd967d29b511bd2b4ebfea

## Mutation proof

Restoring `tests/closures.json` to the handoff head's copy and running `python3 tests/closure.py check --in-dir <recording of tests/class_ratchet.py> --partial` goes red: `INERT READS UNDER-APPROXIMATED`, naming `tests/class_ratchet.py` against `dimension_bus_read.py`, `injected_window.py` and `produce_closed.py`. With this head's copy it passes.

## Null control

On `main`, `python3 -I tools/audit/check_scopes.py --repo . --ref origin/main --round 13` prints `FAIL start evaluation round=13` because `EVALUATION.json` is not in the tree. At this head the same check on `HEAD` reads 0 gaps.

## Figures

none

## Classification

The four new files stay inert under the `dev/audit/` prefix, as round 11's and round 12's evaluation files are on `main`. The three scripts are also listed in `inert_reads` for `tests/class_ratchet.py` and `tests/harness_headers.py`, written by `tests/derive_closures.sh --single` for each. At this head `tests/entities.py`, `tests/closure.py no-copies` and the partial `closure.py check` over `class_ratchet.py` pass.

## Approval

The owner's approving review is owed: `dev/audit/yardstick/` is code-owned.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
