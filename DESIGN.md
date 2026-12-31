# R13-GATE-writer-reviewer, step 1b: the session that wrote is not the session that reviews

Second version. The first is e9ebd5e29c; its review (`RESULT.md` on `probe/pre-t-review-r13-gate-1b-design`, 909ab5001d) asked for six repairs, answered in section 6. Read at `origin/main` 2362d358c0; since the first note only `tools/ci/selftest_closures.json` moved. No predecessor: step 1a is on main (#5040). `tools/ci/` owns the decision; nothing under `custom_components/` changes, so no architecture score or D12 row is owed. "(new)" does not exist yet.

**What changes.** Each seat's git name carries its session's short hash, so every commit says which session wrote it. The reviewer's verdict carries the reviewer's hash in one line. One program compares them. The first pull request only counts, after the merge. A second one refuses.

## 1. The statement, made once, at the start

The hash is the queue's own: `sha256` of the session's id without `cse_` or `session_`, first 12 characters. It is a hash of a random id and names no person; `dev/programme/HANDOVER.md` says so. That commits may show it is settled.

| seat | id it uses | who writes the name | base name |
|---|---|---|---|
| cloud | `CLAUDE_CODE_REMOTE_SESSION_ID`, else `CLAUDE_CODE_SESSION_ID` | `.claude/hooks/session-start.sh` | the one already set, today `hpo-fixer` |
| Claude on a local machine | `CLAUDE_CODE_SESSION_ID` | the same hook | the one its git is configured with: `tvofi` or `hpo-fixer` |
| Antigravity | `HPO_SEAT_ID`, the first 8 characters of its conversation's id, used only when there is no session id | `tools/audit/seat/hpo_exec.sh` | `tvofi`, as today |

- **Git name:** `hpo-fixer b85ea8c0a67b`, as author and committer. The address stays, so GitHub shows the same account. Of the programs on main that read a commit's name, only `update_pr.sh` (185) and two self-tests compare it with a seat's; the carry rules read the address.
- **The base name stays open.** Nothing reads it: `tvofi <hash>` and `hpo-fixer <hash>` are the same session. Each tool keeps the base it has today.
- **The hook writes at each session start**, after everything else and on every path (`OK`, `EXPORTED`, `n/a`), and replaces a hash that is already there. It is also the last line of `--env-lines`: today that output sets the plain name again, and seats run it in each call (tried).
- **It leaves other clones alone:** it writes only in a cloud seat's box, or where git is configured with the seats' address. A contributor's clone gets nothing (tried).
- **Reviewer:** the verdict has a line `Seat: <hash>`, printed by `seats.py me`. A reviewer that another session started as its helper writes `Seat: <hash> helper`. Without an id `me` fails and says: "no session id: do not invent one; leave the `Seat:` line out and say so in the result".

## 2. The comparison

`tools/ci/seats.py ask <pr>` (new) is the one place. It reads the branch's own commits and the `Fix review: merge` comments of the accounts `posted_verdict` in `tools/audit/seat/merge_train.py` accepts.

- **Writers:** the hashes in author and committer of every own commit. A bot counts as a bot only by name and address together, from a fixed list. A merge made by GitHub itself has no writer.
- **Reviewers:** every `Seat:` line of the newest merge verdict, and of others at the same commit. A verdict with no line that says `Carried from <sha>` takes the line of the verdict it names.
- **Answer**, the first that fits: `none` (no verdict), `same` (a reviewer is also a writer), `missing` (a commit or the verdict names no session), `helper` (the only reviewers that wrote are helpers by their own line), `pass`. A failed read is `unread`, never `pass`.

**The limit:** it catches a mistake, not a seat that lies.

## 3. First it counts

- **No caller yet.** `tools/ci/gate.py`, `merge_train.py` and `merge_pr.sh` are not touched. `seats.py report --since <time this merged>` recounts every merge on main, whichever way it was merged, so also those of `.claude/workflows/web-fix-wave.js`. Nothing is stored.
- **What counts as new:** a commit without a hash whose own tree has no `tools/ci/seats.py` was made without the hook in its checkout, and is listed as older. A pull request from a fork is listed apart.
- **Read by** the merge seat (`dev/governance/roles/standing-merge.md`), once a day.
- **The end:** the orchestrator ends it, in one line on #3394 that quotes `seats.py report`: 48 hours and 20 merges, with 0 `missing`, `none` and `unread` on commits made after the merge, and every `same` read and explained by number. `helper` is counted apart and does not hold up the end. Otherwise the cause is repaired and the time starts again. The second pull request quotes that line.

**The second pull request** makes `same`, `missing`, `none` and `unread` refuse, for new commits. The owner approves it. It owes:

1. the three calls above, shown on stored cases, because they count from their first run;
2. `web-fix-wave.js` (92, 508): its merge prompt runs `seats.py ask` too; the source is `.claude/workflows/web-fragments.md`;
3. what makes `gate` ask again after the verdict: a verdict is a comment, and `ci.yml` starts on a review;
4. a contributor's pull request (decision 0017): its author counts as the writer, or none could merge.

**Open, for the owner, before the second pull request and not before this one:** does a review by a helper of the writer's session count? Until then `helper` is only counted.

## 4. The build, file by file (first pull request)

| file | change | test that fails first |
|---|---|---|
| `tools/ci/seats.py` (new) | `me`, `name <base>`, `ask`, `report`; the spike is `spike/seats.py` | its self-test: the 22 cases and 13 new ones, 0 wrong (`spike/selftest.out`); each of 9 parts removed turns one wrong |
| `.claude/hooks/session-start.sh` (66, 73, 103) | the lines of `spike/hook_lines.sh`, last in `env_lines` and on every path | an earlier session's hash is replaced; `--env-lines` ends with the hash; null: a contributor's clone, and no id |
| `delivery_row.sh` (37, 38), `handoff_push.sh` (201, 219), `pr_args.sh` (65), `remerge_main.sh` (31), `hpo_exec.sh` (105, 107), all in `tools/audit/seat/` | the fixed `tvofi` becomes `seats.py name tvofi`; the self-tests that expect the bare name (`delivery_row.sh` 69, `hpo_exec.sh`'s `--env-only`) follow | each one's commit carries the hash; null: without an id, today's name |
| `tools/audit/seat/update_pr.sh` (124, 185) | the same name; 185 compares with the name its own merge used, not with `tvofi` | accepts its own merge under both base names; null: another name is refused |
| the class: `spike/bare_names.py`, in the self-test of `seats.py` | no tool gives a commit a seat's bare name, except listed lines with a reason | on main it finds 9 lines in 6 files; with the change 0 |
| `tools/audit/seat/agy_dispatch_brief.py` (71), `tools/audit/seat/cloud_dispatch.py` | the text for the seat: `env -u CLAUDE_CODE_SESSION_ID HPO_SEAT_ID=<8>` before `hpo_exec.sh`; the `Seat:` line for a reviewer | the text holds the line |
| `dev/governance/roles/fix-review.md`, `dev/governance/roles/standing-merge.md`, `dev/programme/HANDOVER.md` (29) | the `Seat:` line with `helper`, the wording `Carried from <sha>`, "the reviewer never merges main"; the daily count; the name with its hash and what it is | policy: the owner approves |
| `tests/closure.py`, `tools/ci/selftest_closures.json`, `.github/workflows/governance.yml` | the new file is classified, its self-test runs | `tests/entities.py` |

`tools/audit/seat/cloud-setup.sh` is not changed. Mutation targets: the 9 parts, the hook's address condition, line 185. No golden, claim file or budget is meant to move. No hot file.

## 5. What was tried

- **Main's own scripts, in a throwaway repository** (`spike/tools_on_main.sh`), as they are and with the change, with no name set and with the hook's name on each base. Today `update_pr.sh` does not refuse a hashed name: it clears `GIT_AUTHOR_NAME` (73), so its merge has `tvofi` as author and the hash only as committer. That reads `missing`, for good. The repair is the same.
- **Counted on real merges** (`spike/report.out`): the last 20 on main give 15 `missing` and 5 `pass` (only bots) when all commits count as new, and no `missing` when older ones are apart. 8 seconds.
- **Six live reads** (#4967, #5021, #5041, #5048, #5051, #5054): as in `spike/live.out`.
- **Replay of the 27 merges:** the first note's `spike/replay.out`, not repeated. With names, the seven would read `same` if their job texts are right; among the last 20 no `same` is known, and for 13 that is not proven.

**The review's 15 sequences** (`spike/sequences.out`)**:** 11 as wanted. The other 4 are the same as then, and each has its place:

| sequence | answer | where it goes |
|---|---|---|
| a bot the list lacks (`hpo-ledger[bot]`) | `missing` | it has no pull request |
| the reviewer merges main cleanly | `same` | the line in `fix-review.md`; else explained by number |
| a tool commits as plain `tvofi` | `missing` | section 4: no tool does so any more |
| an admitted contributor | `missing` | `report` lists forks apart; item 4 of the second pull request |

**To check first by the builder:** that an Antigravity seat can give its conversation's id in its first command, and that a local seat's git is configured with the seats' address. If not, those seats stay `missing` and the count does not end.

**Refused:** a hash per job text (one session with two jobs would show two); a line in the commit message (owner's ruling on footers, 22 October); the hash in `cloud-setup.sh` (a later session's box would show an earlier session).

## 6. The review's points

| point | answer | section |
|---|---|---|
| 1 | `cloud-setup.sh` dropped; the hook overwrites on every path, and in `--env-lines` | 1, 4 |
| 2 | both tools have a row; the class test found `pr_args.sh` (65) too | 4 |
| 3 | base named for each seat; `update_pr.sh` tried under both | 1, 4, 5 |
| 4 | the answer `helper`; whether it counts is open | 1, 2, 3 |
| 5 | the review's text, with `none` and the orchestrator | 3 |
| 6 | `web-fix-wave.js` named; counted now, asks in the second | 3 |
| a, b, g | "never merges main"; forks apart, then item 4; the tree of the commit decides what is new | 3, 4, 5 |
| c, d, e | `me` fails without an id and the session's id wins; every `Seat:` line is read; the wording is in `fix-review.md` | 1, 2, 4 |
| f | dismissed by the review | 5 |
