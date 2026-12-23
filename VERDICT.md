Fix review: merge 13841ad612e632f8f7647336fb530f23c1778e6d

bus-nonce: 19a2339541e19aa6278252087b2d7ab5
Round 1, full scope. Merge base `d61fb33`; the diff is 11 one-line files under `dev/programme/delivery/`, nothing else.

## Steps

1. Mutation proof: the body says n/a (record-only) and that holds: no production, test or check line is in the diff. In its place I planted 7 bad rows on the guard's row predicate (wrong sha, wrong number, edited title, still open, trailing text, edited own row, unmerged pull); all 7 were refused (`ev/rederive.txt`).
2. Harness: there is no finder's harness for a record beat. `ev/rederive.py` is reviewer-built. All 10 merged rows are byte-equal to a row built from the REST API's title and merge commit without the generator, and each merge is an ancestor of the merge base. The generator re-run at the merge base plans the same 10 rows byte for byte, with and without main's roster. Both ends: `tests/delivery_status.py` lists overdue merges at the base and `11 rowed, 4 pending, 0 overdue` at the head.
3. Null control: the guard refuses none of the 11 real rows. `record_row.py --automerge-check` at this head, also with `--require-green`: `AUTOMERGE OK`, exit 0. `record_row.py --self-test`: exit 0.
4. Claims: `env_drift.py --all` against the merge base: `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE`, exit 0 (`ev/env_drift.txt`). `--claims-only` is ok. No claim file is in the diff.
5. `VERSION`, the manifest, `RELEASE_NOTES.md`, `custom_components/` and `tests/` are untouched.
6. Class: the set is the merges reachable from the base that lack a truthful row. At the head the ledger leaves only #4834, #4839, #4844 and #4860 pending; all four merged after this head's base, so none is a miss. The D12 matrix has no row to reach.
7. The body's head SHA is the head measured.
8. The body quotes no count. Its base sha does not re-derive: see the note.
9. Harness disclosure is in step 2.
10. Forward-carry is `none`; `carry_audit.py check` on the body exits 0.
11. Checks: the pull_request run at this head is green (`gate` 158444239974, the newest). The two red `gate` runs here, and the two at the earlier head `6d974e6`, each say only that another run at the same head "is still being judged; their gate decides" (`ev/red_history.txt`): superseded, no defect in this diff. `e2043e9` has no red. These three heads are the ones the approvals name; any other earlier head is UNCHECKED. `mutation` is green and draws nothing from a record-only diff; no conclusion here rests on it.
12. The head was re-read just before publishing: open, still 13841ad, no check pending.
13. `git merge-tree --write-tree origin/main` exits 0 at main `6502411`: no conflict.
14. The only instrument the diff moves is the delivery ledger, and each row that moves it is a real merge (step 2).
15. No code, so no architecture question.
16. No actuator write.
17. No UI or SVG.

## Notes

- Note: stale-body: the body says the rows were computed against main at `352b31b`, but the row commit's parent is `d61fb33`, and the #4835 row could not come from `352b31b`. The workflow passes its trigger commit as the base while the job resets to the newer main. The rows are right; only that sentence is off. Carry: dismissed: wording only, the rows re-derive at the real base

RESULT rows re-derived: 10 of 10 equal, own row valid
RESULT planted mutants refused: 7 of 7
