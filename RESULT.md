Design ready: e9ebd5e29cb86f346ad2287b4f2987fbf4f24f22

Group R13-GATE-writer-reviewer, step 1b. DESIGN.md (76 lines) and the spike are on refs/heads/design/r13-gate-1b, based on origin/main 0d0f03a973b79b36ec1d424b0c1d34931c59a45f.

- **Statement:** the session's hash, by the claim commit's own formula, set once at the start as part of the git name (`hpo-fixer b85ea8c0a67b`). The reviewer's verdict has one line `Seat: <hash>`.
- **Comparison:** `tools/ci/seats.py ask` (new), called by `gate.py`, `merge_train.py` and `merge_pr.sh`.
- **At first it only reports.** The two days end with 20 merges, no healthy hit and no missing name on new commits.
- **Replay, as origin is today:** the seven: 7 reported, all for missing names. Last 20: 16 reported, all for missing names; 4 pass, written only by bots.
- **Replay, with names:** no healthy merge among the 20 is known to be reported wrongly. That is fully known for 3; for 13 some or all writers are unknown. All seven would read "same session" if the job texts are right; origin does not show it.
- **Cost:** 1.3 seconds a call by median, 2.7 at most; about 3 seconds a merge.

Run here: the spike's 22 cases (0 wrong; each of 7 parts removed turns one wrong), the live read of all 27 merges, a trial of pick, rebase, amend and commit-tree, and six self-tests with and without the hash in the name.

Not settled:
1. The self-test of `update_pr.sh` did not end in 100 seconds here, with either name.
2. Whether an Antigravity seat can give its conversation's id in its first command was not tried; the builder checks it first.
3. A session that starts fixer and reviewer as two helpers gives both one hash, so that review is reported as "same".
4. `brief_lint.mjs` reads only JSON plans, so it cannot check this note. Its paths and line numbers were checked by hand.

question for the owner: may commits show the seat's 12-character hash in the name, as in `hpo-fixer b85ea8c0a67b`? Recommended: yes; it costs nothing, and the name is public.

Token count: not reported by this seat's harness.
