Design done: 099ac6131426e10b9c76e8e4b10d0e54195f29ae

Group R13-GATE-writer-reviewer, step 1b, second version. Note: `DESIGN.md` on `handoff-wip/r13-gate-1b-design-2`, one commit on top of e9ebd5e29c. Its spike lies beside it. Read at main 2362d358c0.

| point of the review | answer in the note | section |
|---|---|---|
| 1, the hash frozen in `cloud-setup.sh` | row dropped; the hook overwrites at each session start on every path. New: the hook's `--env-lines` set the plain name again, so the hash is their last line too | 1, 4 |
| 2, tools that commit as plain `tvofi` | rows for both, plus `pr_args.sh` (65), which the class test found; on main 9 lines in 6 files, 0 with the change | 4 |
| 3, `update_pr.sh` and the base name | base named for each kind of seat, both work. Corrected: today the script does not refuse a hashed name, because it clears `GIT_AUTHOR_NAME` (73); its merges would read `missing` instead. Line 185 now compares with the name its own merge used | 1, 4, 5 |
| 4, a helper's review | the answer `helper`, counted apart, never `pass` | 1, 2, 3 |
| 5, the end | the review's text: `none` included, the orchestrator ends it | 3 |
| 6, `web-fix-wave.js` | named; counted now, its prompt asks in the second pull request | 3 |
| a, the reviewer merges main | a line in `fix-review.md`: never | 4, 5 |
| b, contributors | forks listed apart now; owed by the second pull request | 3, 5 |
| c, no id | `me` fails with the review's text; the session's id wins | 1, 4 |
| d, two verdicts in one comment | every `Seat:` line is read | 2, 4 |
| e, `Carried from` | the wording is in `fix-review.md` | 4 |
| f, `hpo-ledger[bot]` | dismissed by the review | 5 |
| g, old branches | a commit without a hash whose own tree lacks `seats.py` counts as older | 3 |

Settled answers taken over: the hash may be shown; no lines in `gate.py`, `merge_train.py` or `merge_pr.sh` in the first pull request.

**Open, for the owner, before the second pull request:** does a review by a helper of the writer's session count?

## Run

- `spike/seats.py --self-test`: the 22 cases and 13 new ones, 0 wrong; each of 9 removed parts turns at least one wrong
- the review's `sequences.py` against the new spike: 15 sequences, 11 as wanted. The same 4 differ as in the review (3c, 4b, 5, 6); the note says where each goes
- `spike/tools_on_main.sh`: main's own lines from five of the scripts, `hpo_exec.sh` whole, and the hook's new lines, in a throwaway repository, under both base names and with none
- `spike/bare_names.py` on main and on the changed copies
- `seats.py report` over the last 20 merges, and six live reads

## Not run

- `replay.py` over the 27 merges and its collectors; the first note's output stands
- the other 21 live reads
- `update_pr.sh`, `open_pr.sh` and `handoff_push.sh` from start to end, and the self-tests of the changed scripts (only the lines that set or check a name were run)
- the hook inside a real session start; its new lines were run by themselves
- anything on a local machine or in an Antigravity seat. That a local seat's git is configured with the seats' address, and that an Antigravity seat can give its id in its first command, are for the builder to check first
- `brief_lint.mjs`: it reads JSON plans, not this note; the note's full paths were checked against the tree

Token count: not reported by this seat's harness.
