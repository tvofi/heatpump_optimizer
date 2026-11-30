Fix review: merge 6bd6e8ea9b90539a3914413868a47c43c16e84cd

bus-nonce: 7e35a61b40432a49a332f0e500d6f277

Round 1 (first review of this head). The diff is record-only: nine `dev/programme/delivery/<N>.md` row files, base 908956ba3ceba1747fd7eb9f403fdddd32fc2de3, no production, test or instrument code.

## Evidence

- RESULT classify: `merge_train.py classify 6bd6e8ea9b90539a3914413868a47c43c16e84cd --pr 3979` printed `GREEN 6bd6e8ea9b90539a3914413868a47c43c16e84cd pending: none red: none`, rc 0 (ev/classify.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 6bd6e8ea9b90539a3914413868a47c43c16e84cd` exited 0 with no conflict (ev/merge-tree.txt).
- RESULT facts: for each of the eight cited PRs, the REST API (ev/api_facts.json) reports merged into main at the SHA the row and body quote: 3947 167c125, 3956 c0dd3f3, 3962 3bc1597, 3965 ba5227b, 3966 bf747c8, 3970 7a9d34d, 3974 4c44f71, 3975 afff05d.
- RESULT rows: `record_row._row_refusal` against those live facts accepts seven of the eight rows, byte-equal to the neutral generated line, plus the own open row 3979. #3947 is refused only for its group tail ` (R11-ARCH-fabric-learner).`; the SHA and the title are correct, and the group is spelt exactly as `wave-r11-groups.json` spells it (ev/rowcheck.txt).
- RESULT mutation (step 1, built by this reviewer, not a finder's harness): there is no production line to delete. A targeted mutant on each row, replacing the merge SHA with 0000000, is refused by `_row_refusal` in all 8 cases (ev/rowcheck.txt).
- RESULT automerge: `record_row.py --automerge-check --pr 3979 --head 6bd6e8ea9b90539a3914413868a47c43c16e84cd` prints `AUTOMERGE REFUSE #3979: #3947: the row is not the API's facts`. That is why this review is manual; the cause is under Findings.
- `python3 tests/delivery_status.py` at the head: exit 0. It reports three pending rows (#3960, #3976, #3805), not overdue, and states it is not a required context.
- Step 5: VERSION, the manifest version and the RELEASE_NOTES heading are untouched (the diff names only row files).
- Step 4: no golden or claim file is in the diff.
- Step 8: the body's one figure (`python3 tests/delivery_status.py`) names its instrument; figure_lint resolved 1 of 1 at the head.
- Red checks: the only red at the head is `tests / nightly-status`. It is not in the `merge_train.py owed-reds` set (ev/owed-reds.txt), so it owes no answer and blocks nothing. `gate` is success at this head.
- The role contracts are unchanged between the merge base and origin/main (`git diff <base>...origin/main -- dev/governance/roles/` is empty).

## Findings

- Follow-up: `tools/audit/seat/record_row.py` disagrees with itself on group case. `row_line` writes a roster group verbatim, and round-11 groups are mixed-case (`R11-ARCH-fabric-learner`). `GROUP_TAIL` (`r" \([A-Z][A-Z0-9.-]*\)\."`, l.630) accepts only upper-case tails, so `--automerge-check` refuses a row its own generator wrote and sends a correct record PR to a manual review seat. Control (ev/rowcheck.txt): `row_line(...,'R11-ARCH-FABRIC-LEARNER')` is accepted, `row_line(...,'R11-ARCH-fabric-learner')` is refused. Null control: the seven rows without a group tail pass. This does not block the PR: the row content is correct. Carry: dismissed: no receivable destination exists for this reviewer to route to. R11-CLOSEOUT-CLEANUP is carries-open, R11-CARRY-BEAT-RECORD and R11-INTAKE-R10-RESIDUE are deferred, no open issue owns tools/audit/seat/record_row.py, and a review seat may not file one; the orchestrator owes the routing (fix, else file, by CLAUDE.md)
