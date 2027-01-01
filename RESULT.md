Fix done: ece06625818b6ac1cb14f3886a2c6616140e952d

The review's two blocks and its notes N1 to N5 are repaired. Code: `handoff-wip/r13-gate-1b`. Body and title: `BODY.md`, `TITLE.txt`. Main 8eef4ff1b8 is merged in; main has two pull requests more, which merge without a conflict. No pull request and no comment was made. No budget is raised.

| item | now |
|---|---|
| B1 | `remerge_main_selftest.py` copies the name's files: 11 checks, 0 failed |
| B2 | one shared file, `tools/audit/seat/seat_name.sh`, used by `pr_args.sh` (and through it `handoff_push.sh`, `remerge_main.sh`, `update_pr.sh`, `open_pr.sh`), `delivery_row.sh`, `hpo_exec.sh` and the hook. Absent, failing or silent for about five seconds: the plain base name, one line on stderr, the work goes on. Each caller but `open_pr.sh`, which merges by the same function, has the three cases in a self-test; the three checks that pinned the stop are turned round |
| N1 | `report` takes a date or a time and refuses anything else, a commit's sha included; `standing-merge.md` says so |
| N2 | an answer that is no JSON or lacks a field is tried again, then `unread` |
| N3 | both session ids are cleared in both texts |
| N4 | `seats.py`'s self-test reads both texts, and sees the second copy or a missing `-u` in either |
| N5 | `HANDOVER.md` says what to do without a hash and without a name; the hook prints its `seat name:` line on stdout too |
| N6 | stays dismissed |

Found beside the review, and repaired:
- `tools/policy/agreement.mjs` refused the reviewed head: `seats.py` and its self-test held four patterns that two other programs also hold, unregistered. That turned `ci_predict.py --self-test` red (5 checks). `seats.py` now uses `proof_watch.py`'s readers.
- `tests/throwaway_git.py --check` refused the reviewed head too: `seats_selftest.py` held a raw `git init`, which turned `prepr.sh --self-test` red. It uses the shared helper now.
- `update_pr.sh` asked for the name twice, so a name that came late once would have failed its own check. A program now asks once.

Runs:
- Every self-test step whose recorded closure holds a file of this diff ran to its end, 0 failed. Those whose files the last commits change ran again after them; `BODY.md` says which ran at which commit.
- The gate ran in full at 8441368bd0, before the last commits, which change self-tests, the fake they use and recorded read sets. One red: `tests/typing_ruler.py`, 29 mypy errors, with the same output at the merge base in the same box.
- `prepr.sh` ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, rc 0; its log says the code steps were skipped. Most of those steps were run one by one and pass; not the diff mutants over `seats.py`. Red history was not read here.
- Nine mutants of the new rules, one at a time: each turns a self-test red.

Not run: `report` on a real period, the tools against GitHub, and anything on a local machine or under bash 3.2, which `seat_name.sh` is written for. Notes 5 and 10 and the two local-machine checks stay carried in the body. Policy text waits under `## Approval`.
