R12-SIMPLIFY-P16: card lists and the fuse question held once. 17 of the group's rows are done and 30 are left in; verification is incomplete (see Red checks). The head is batch F's candidate c19f3a29a94d with this branch on it.

Removed, one line each, with what decided it:

- Idle sub-codes (J0114-J0116): held once; `IDLE_SUB_LINE` decides order and family.
- Advisor opt-ins (J0136-J0145, J0147): one `ADVISOR_OPT_IN` table.
- Null-root guard before the scenario toggle (FC-047): the only caller always passes the dialog.
- Fuse question's set-back stamp (F-092, F-113): `FuseWatch.due` holds the instant the question is next due. New stored key `fuse_advisor_due`, at most a week ahead; the old stamp is still read; a downgrade asks once again. One `.get` on the old stamp, so a bad stored due value does not drop the verdict.

Left in, with the reason:

- J0016-J0019, J0109: removing them moves the zoom buttons.
- J0033-J0036: another ordering could change Tab order.
- J0126-J0130: needs a new backend attribute.
- J0146, J0171: changes visible text.
- J0372, J0373, J0380, J0660, J0701-J0703, J0803: the process view, which is R12 P17's.
- D1C-002, D1C-003, D1C-013, D1C-014: showing a stored day end of 0 as 24 drops the warning while the plan still runs no day hours; `tests/card.mjs` pins the warning.
- D1-252: the value is the hot-water flag, not a day end; merging it changes stored config.
- n492: only one form exists on this base.

Combination matrix: the card changes are markup held once, and the fuse change moves no plan input, solver or plant. No D12 per-row comparison was run; that is open for review.

## Head

`8d5cf276192e1cd5f33f6e20123b0363ed91727f`

`origin/main` at fa4cebecc8 was merged in after batch F (1497b578ca); the checks listed under Red checks as passed ran at ee0768ab5a, before that merge and before the pin commit.

## Mutation proof

The 8 mutation sites the diff adds in `fuse_advisor.py` are each killed by `tests/features_cycle.py` and pinned (`tests/mutation_table.py --scope changed --base origin/main --pin-killed --scripts tests/features_cycle.py`: 8 pinned, 0 unpinned). Four stale `FuseWatch.review` pin files are deleted. No full mutation lane was run.

## Null control

`tests/card_drift` states: identical in 50 states, and the opt-in differential over 288 combinations: 0 differing (both at df934b2904, before the merge of batch F's newer head).

## Figures

- card and production line counts: `git diff --shortstat origin/main 8d5cf276192e1cd5f33f6e20123b0363ed91727f`
- structure ratchet, moved down only: `python3 tests/structure.py`
- architecture score before and after: not measured; run `python3 tools/audit/archscore/score.py --diff origin/main 8d5cf276192e1cd5f33f6e20123b0363ed91727f`

## Red checks

Not green or not run:

- `tests/entities.py`: not finished; in the build box it was killed for memory. Cause unknown.
- `tests/arch_score.py`, `tests/arch_score_head.py`: not finished at ee0768ab5a. At df934b2904 the first failed on a perturbation arm that fails the same way at the base.
- `tests/harness_headers.py`: 1 of 119 failed at df934b2904, naming a file this branch does not add.
- `tests/stress.py`: failed at df934b2904 on a CPU ratio; no solver file is touched; the base was not run.
- Passed at ee0768ab5a: `tests/card.mjs`, `tests/features.py`, `tests/features_cycle.py`, `tests/finite_boundary.py`, `tests/structure.py`.
- `prepr.sh` and the full gate: not run.

## Forward-carry

The process-view rows listed above are assigned to P16 in the judge's table and fenced to P17 by the brief. Carry: R12 P17

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
