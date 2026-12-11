Fix review: blocked d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4 ci-red: required gate reads red at this head (edit run 48733541850 deferral; code run gate green), classify RED

bus-nonce: 39c064112ad9485bd7064fd4eb14bf63

Round: 1 (first review of #4235; no --reviewed-head).

## Block

- `merge_train.py classify d1203b5... --pr 4235` exits 1 with `RED d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4 pending: none red: gate`, steady across polls from 09:01 to 09:05Z (`ev/classify-final.txt`). A head still red takes no merge verdict (C8). The red is the edit run's `gate` (id 149809876524), which failed by design by deferring to the code run 48733540323. That run's `gate` (id 149826533866) is `success`, but `latest_runs` keeps the worse gate of each suite, so the deferral red stands until that edit-run gate is re-judged. I review content, not reruns: the role forbids re-running the gate, and I found no code, test or harness defect. Once a re-judged gate reads GREEN at this same head, a re-review owes only that check-state delta: every content check below passed at this head.

## Evidence

- Scope: the three-dot diff `13ff565...d1203b5` changes 17 files, all `dev/programme/delivery/<N>.md` row files (`ev/changed-files.txt`); `VERSION`, the manifest version and the `RELEASE_NOTES.md` heading are untouched (step 5). No production, test, check, budget, closure or claim file moves (steps 4, 14: nothing to compare).
- Rows against the API (`ev/rows-vs-api.txt`): each of the 16 merged rows names a pull request the REST API reports `merged` into `main` at the cited 7-hex merge commit, each merge commit is an ancestor of `origin/main`, and each title matches the API title. #4235's own row is the generated `**open**` self-row.
- Step 1 / round note: `vacuous_probe.py` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. The body's `n/a` mutation proof holds: the diff has no production line, so there is nothing to delete (`ev/checks.txt`).
- Steps 2, 3, 8: the body names no finder's harness and no quantified claim. Its one figure, `python3 tests/delivery_status.py`, re-derives at the head: `DELIVERY STATUS OK -- 0 rowed, 2 pending, 0 overdue` (#4238 and #4202, merged after this beat's base).
- Step 6: one-seam class. The diff is record rows with no D12 axis, so no D12 matrix row is reached.
- Step 7: the body's `## Head` is `d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4`, the head reviewed here, computed against `13ff565`, which equals `git merge-base origin/main <head>`.
- Step 10: the body's `## Forward-carry` is `none`.
- Step 13: `git merge-tree --write-tree origin/main <head>` exits 0 (tree `b7df2b5`), so there is no conflict.
- Step 11: the owed-reds set (`merge_train.py owed-reds`, `ev/owed-reds.txt`) does not contain `tests / nightly-status`, which is the one red check run besides the edit run's `gate`. That red is unowed and blocks nothing. The body answers it anyway.
- The `gate` check runs at the head (REST `check-runs`): the edit run 48733541850's `gate` (id 149809876524) failed by design with `FAIL run(s) [48733540323] at this head are still being judged; their gate decides`. The code run 48733540323's `gate` (id 149826533866) concluded `success` at 07:53:28Z. The first `merge_train.py classify` read was `RED ... red: gate` (rc 1, `ev/classify-first.txt`). Later reads print `WAIT ... pending: gate red: none` (rc 3) while the gate is re-judged. The steady final read is RED (`ev/classify-final.txt`); see Block.
- `record_row.py --automerge-check --pr 4235` refuses on #4164 alone, so this record PR needs a manual review, which is this seat. The cause is under Findings. The #4164 row is factually correct (`merged eb3ee67`, API title) plus the group suffix `(R11-SEAM-docs)`.

## Findings

- Follow-up: `tools/audit/seat/record_row.py:636` `GROUP_TAIL = re.compile(r" \([A-Z][A-Z0-9.-]*\)\.")` accepts only upper-case group suffixes. The roster has mixed-case group names (`R11-SEAM-docs` in `dev/programme/rosters/wave-r11-groups.json`), and the row writer keeps such a suffix on a rewrite. So `--automerge-check` refuses a correct row and sends the record PR to manual review. Measured at this head: the refusal names #4164 only, the only row whose suffix holds a lower-case letter; the 15 merged rows with no suffix pass (null control). Not a defect of this diff: the row is the writer's own output. Carry: dismissed: no receivable owner (R11-CARRY-BEAT-RECORD is deferred, #201 has no live group or carry file) and this seat may push only its probe ref; left for the orchestrator to cut a group for it
