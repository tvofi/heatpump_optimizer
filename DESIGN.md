# R13-GATE-writer-reviewer, step 1b: the session that wrote is not the session that reviews

Read at `origin/main` 0d0f03a973b79b36ec1d424b0c1d34931c59a45f. No predecessor: step 1a is on main (#5040). Only step 1b, cut as the review of 1e94f8dacc asked. `tools/ci/` owns the decision; nothing under `custom_components/` changes, so the architecture score stays and no D12 row is owed. "(new)" does not exist yet.

**What changes.** Each seat's git name carries its session's short hash, so every commit says who wrote it. The reviewer's verdict carries the same hash in one line. One program compares them. At first it only reports.

## 1. The statement, made once, at the start

The hash is the queue's own: `sha256` of the session's id without `cse_` or `session_`, first 12 characters. In the box that wrote this note the formula gives b85ea8c0a67b, which is what its claim commit says.

| seat | id it uses | where it is written |
|---|---|---|
| cloud, from the queue | `CLAUDE_CODE_REMOTE_SESSION_ID` | the claim commit (`seat=<hash>`, exists), and the git name below |
| Claude on a local machine | `CLAUDE_CODE_SESSION_ID` | the git name; `.claude/hooks/session-start.sh` sets it for the whole session |
| Antigravity | the first 8 characters of its conversation's id, which its verdicts already sign with (9759c17b) | `HPO_SEAT_ID=<those 8>` before `tools/audit/seat/hpo_exec.sh`, which sets the git name |

- **Git name:** `hpo-fixer b85ea8c0a67b` in place of `hpo-fixer`, as author and committer; the address stays, so GitHub shows the same account. No new ref, no trailer, no line in a commit message.
- **Why the claim commit alone is not enough:** it says which session took a job, not which commits it made. Of 384 commits by seats in the last 20 merges, claims and job texts explain 90 (`spike/replay.out`). It stays the start statement of a cloud seat, and a person can look a hash up there.
- **Tried in a throwaway repository:** a commit only checked out keeps its writer; one that is picked, rebased or amended keeps its author and gains the second seat as committer; `git commit-tree` carries the name too. These were points 2, 3 and 4 of the review.
- **Reviewer:** the verdict file has a line `Seat: <hash>`, printed by `seats.py me`. The verdict is posted word for word, so the line reaches the pull request. This also works for today's verdicts, which come as a comment without a `verdict/<pr>` ref.

## 2. The comparison

`tools/ci/seats.py ask <pr>` (new) is the one place. It reads the branch's own commits (GitHub's compare, all pages) and the `Fix review: merge` comments of the accounts `posted_verdict` in `tools/audit/seat/merge_train.py` already accepts.

- **Writers:** the hashes in author and committer of every own commit. A bot counts as a bot only by name and address together, from a fixed list. A merge made by GitHub itself has no writer.
- **Reviewers:** the `Seat:` lines of the newest merge verdict, and of others at the same commit. A verdict with no line that says `Carried from <sha>` takes the line of the verdict it names.
- **Answer:** `same` (a reviewer is also a writer), `missing` (a commit or the verdict names no session), `none` (no verdict yet) or `pass`. `same` is said even if other commits are unnamed.

Three places call it and print its line: `main()` in `tools/ci/gate.py`, `land` in `tools/audit/seat/merge_train.py` before its merge call, and `tools/audit/seat/merge_pr.sh` before its own. A failed read prints `unread`, never `pass`.

**The limit:** it catches a mistake, not a seat that lies.

## 3. First it reports

- **Counted:** `seats.py report --since <time this merged>` recounts every merge on main from GitHub: how many `pass`, `same`, `missing`, `none`, `unread`, with numbers. Nothing is stored. Commits older than that time are listed apart; open branches hold many.
- **Read by:** the merge seat (`dev/governance/roles/standing-merge.md`), once a day. It reads every `same` and says healthy or not, in one line on #3394.
- **Ends** after 48 hours and at least 20 merges, with no healthy `same` and no `missing` or `unread` on newer commits. Otherwise the cause is repaired and the two days start again.
- **Then** a second pull request makes `same`, `missing` and `unread` refuse, for commits newer than the first one's merge. `gate` then says "reviewer not asked" while no verdict stands. The owner approves it.

**The healthy case to watch:** a session that starts its fixer and its reviewer as two helpers gives both the same hash (tried: a helper's hash equals its parent's). `.claude/workflows/web-fix-wave.js` works that way. It reads `same`. If it occurs, the owner decides whether such a review counts.

## 4. Replay

| merges | read from origin as it is (`spike/live.out`) | what is known about the sessions (`spike/replay.out`) |
|---|---|---|
| the seven | 7 `missing` | origin does not say who wrote. If the job texts are right (last commit and verdict by one session), all 7 read `same` with names |
| last 20 on main | 16 `missing`, 4 `pass` (only bots wrote: #5032, #5046, #5054, #5055) | 3 fully known (#5034, #5039, #5051): writers and reviewers differ. 10 known in part: no overlap. 3 without a known writer (#5036, #5045, #5050) |

- **Reported today: 16 of 20, all for missing names, since no commit carries one yet.** With names: no `same` is known among the 20, so no healthy merge is known to be reported wrongly. For 13 of them that is not proven, because some or all writers are unknown.
- The writer is worked out from job texts and times, so it can be wrong for single commits. Commits named `tvofi` come from a local machine and count as unknown.
- 412 claims since 28 December came from 400 sessions. Eight took more than one job; by the jobs' names none wrote and reviewed the same work.

**Cost:** 1.3 seconds a call by median, 2.7 at most (27 pull requests, up to 250 commits; four side by side). A merge asks in `gate` and at the merge call: about 3 seconds, and 4 to 8 GitHub reads a call.

## 5. The build, file by file

| file | change | test that fails first |
|---|---|---|
| `tools/ci/seats.py` (new) | `me`, `name <base>`, `ask`, `report`; the spike is `spike/seats.py` | its self-test: 22 cases, 0 wrong; each of 7 parts removed turns one wrong (`spike/selftest.out`) |
| `tools/audit/seat/cloud-setup.sh` (76), `.claude/hooks/session-start.sh` (66 to 87) | the four git variables carry the name; the hook writes them in every session, also where it prints `n/a` today | both self-tests: with a session id the name ends in its hash; null: without one, today's name |
| `tools/audit/seat/hpo_exec.sh` (105), `tools/audit/seat/remerge_main.sh` (31) | `tvofi` becomes `tvofi <hash>` | a merge by each carries the hash |
| `tools/audit/seat/update_pr.sh` (185) | accepts `tvofi` with or without a hash | `tvofi <hash>` passes; null: another name is still refused |
| `tools/audit/seat/agy_dispatch_brief.py`, `tools/audit/seat/cloud_dispatch.py` | the text for the seat: `HPO_SEAT_ID`; the `Seat:` line for a reviewer | the text holds the line |
| `tools/ci/gate.py`, `tools/audit/seat/merge_train.py`, `tools/audit/seat/merge_pr.sh` | print the line of `ask` | the line is printed; null: outcome and return code are the same for all four answers |
| `dev/governance/roles/fix-review.md`, `dev/governance/roles/standing-merge.md`, `dev/programme/HANDOVER.md` (29) | the `Seat:` line; the daily count; the name with its hash | policy: the owner approves |
| `tests/closure.py`, `tools/ci/selftest_closures.json`, `.github/workflows/governance.yml` | the new file is classified, its self-test runs | `tests/entities.py` |

Mutation targets: the 7 parts, and the call itself in each of the three callers. No golden, claim file or budget moves. Hot files: `tools/ci/gate.py` and `tools/audit/seat/merge_train.py`.

- **Other readers of a commit's name:** the self-tests of `cloud-setup.sh`, `delivery_row.sh`, `hpo_exec.sh`, `body_push.sh`, `app_comment.sh` and `session-start.sh` give the same result with and without a hash in the name (`spike/names.sh`). That of `update_pr.sh` did not end in 100 seconds under either name, so the builder runs it; `remerge_main.sh` has none.
- **To check first:** that an Antigravity seat can give its conversation's id in its first command. If not, those seats stay `missing` and the two days do not end.

**Refused:** a hash per job text (one session with two jobs would show two; that is the seven merges); a line in the commit message (owner's ruling on footers, 22 October); the body's own ref (none of the five merges of 31 December checked has one).

question for the owner: may commits show the seat's 12-character hash in the name, as in `hpo-fixer b85ea8c0a67b`? Recommended: yes; it costs nothing, and the name is public.
