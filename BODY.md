The convergence record (#4961) proposes each bug's cause with `loop_ledger.py --propose-cause` and leaves the confirmation to the fix reviewer. The reviewer's contract did not ask for the command to be run or for the verdict to name the cause. It now does, once, at the end of step 11. Closes the last policy sentence of R12-OWNER-BUG-CAUSE. Base: `handoff-wip/r13-policy-standin` at e6bae18a88a236ef08bd2b391d5e840cd86543ac, which touches `fix-review.md`.

| old (step 11) | new (end of step 11) |
|---|---|
| **A bug's recorded cause (`caused_by`) is yours to confirm or correct**, in the verdict, never the fixer's. | **Every bug the fix closes:** run `loop_ledger.py --propose-cause <base> <head> --files <its files>`; your verdict names the `caused_by` you confirm, or your correction and its `note`, never the fixer's. |

Cuts in `dev/governance/roles/fix-review.md`, each a date or an issue number that carries no duty:

| step | cut |
|---|---|
| 1 | `tvofi 2026-11-07` |
| 9 | `(#1588)` |
| 11 | `(#1144)` |
| 11 | `(#1120)` |
| 11 | `(tvofi, 2026-09-30)` |
| 12 | `(tvofi 2026-11-09)` |

No cap is raised and the file does not grow.

## Head

2c7cf89e37b1da0f786e519eb965253f9bc09b3c

## Mutation proof

n/a: contract text only; no production line and no check changes.

## Null control

At the base the file holds the old sentence in the table and no instruction to run the command.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
