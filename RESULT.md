Design review: revise e9ebd5e29cb86f346ad2287b4f2987fbf4f24f22 class-open

Group R13-GATE-writer-reviewer, step 1b. `D:` names a section of DESIGN.md. Main is still at the note's base, 0d0f03a973. Reviewed on the assumption that commits may show the hash in the name.

**In short.** The comparison is right: the 22 cases pass and it answered all my dispatcher, repair and amended-bot sequences as wanted. What is not ready is how the name gets onto commits, and how the reporting time ends. Six points, each a line or a row in the note; no new mechanism is needed.

## Blocking points

1. **D:5, `tools/audit/seat/cloud-setup.sh` (76): the hash would be frozen into another session's box** (`architecture-unsound`). This is the environment's setup script. `write_profile` writes the name's value into a file at setup, and Claude Code's documentation says setup scripts are cached. In `harness/freeze.sh` a later session reads the setup session's hash from that file. The line `${GIT_AUTHOR_NAME:-...}` also keeps an old name that is already set. Wanted: drop this row. Only `.claude/hooks/session-start.sh` adds the hash, at each session start, and it overwrites a name already set, also on the path where `--check` says OK.
Carry: R13-GATE-writer-reviewer
2. **D:5, two tools that commit as plain `tvofi` are missing from the table** (`class-open`). `tools/audit/seat/handoff_push.sh` (201 and 219) and `tools/audit/seat/delivery_row.sh` (37, which `open_pr.sh` and `update_pr.sh` load) set the name themselves, over whatever the session has. Each such commit reads `missing` for good, and the two days cannot end. Wanted: both rows, and one test that no tool outside a self-test sets a seat name without the hash.
Carry: R13-GATE-writer-reviewer
3. **D:1 and D:5, on a local machine the new name stops `tools/audit/seat/update_pr.sh`** (`architecture-unsound`). The note gives a local Claude session a hashed name but does not say which base name. The only one it shows is `hpo-fixer`. The script commits with `-c user.name=tvofi`; a name in the environment wins over that (tried). Line 185 accepts only `tvofi`, and the note keeps "another name is still refused". So the script would refuse each update from such a session that makes a new commit. Wanted: name the base for each kind of seat, and test this script with the hook's own output. The choice between the two names is still open with the owner (`dev/audit/rca/R12-FRICTION-seat-identity.md`); accepting both bases needs no ruling.
Carry: R13-GATE-writer-reviewer
4. **D:3, a review by a helper reads `same`, and then the two days never end** (`architecture-unsound`). See question 4. The end asks for no healthy `same`, but this case is known today and is how the local seats work. Wanted: the repair in question 4.
Carry: R13-GATE-writer-reviewer
5. **D:3, the end leaves out the worst answer and names nobody** (`architecture-unsound`). `none` at a merge means a person's or seat's commits went in with no merge verdict. The end lists `same`, `missing` and `unread`, not `none`. Nor does it say who declares the end. Wanted: the text in question 3.
Carry: R13-GATE-writer-reviewer
6. **D:2, "three places call it" is not every path a seat merges by** (`class-open`). `.claude/workflows/web-fix-wave.js` (508, prompt at 92) merges with `merge_pull_request` and asks only for a green `gate`. See question 5. Wanted: name this path. While it only reports, `report` counts it afterwards; before anything refuses, its prompt must run `seats.py ask` as well. The source is `.claude/workflows/web-fragments.md`.
Carry: R13-GATE-writer-reviewer

## The questions

**1. The spike and my own sequences.** 22 cases, 0 wrong; each of the 7 removed parts turns at least one wrong. Mine are real commits in a throwaway repository (`harness/sequences.py`, 15 cases):

| sequence | answer |
|---|---|
| a dispatcher picks two seats' commits; a third seat, one of the writers, or the dispatcher reviews | `pass`, `same`, `same`: right |
| the reviewer repairs; the old verdict is carried, or a second reviewer judges the repair | `same`, `pass`: right |
| a bot commit on top; the reviewer amends the bot's commit | `pass`, `same`: right |
| another seat merges main; the reviewer merges main | `pass`: right; `same`: see note a |
| a commit by one of the tools of point 2 | `missing`: point 2 |
| an admitted outside contributor | `missing`: note b |
| `hpo-ledger[bot]`, which the list lacks | `missing`: note f |
| two helpers of one session; no verdict at all | `same`, `none`: as the note says |

Six live reads (#4967, #5021, #5041, #5048, #5051, #5054) give the answers in `spike/live.out`.

**2. Can a hash be wrong, shared or taken?**
- **Read rightly here:** `seats.py me` gives c72f97ccaaff, which is what my claim commit says.
- **Two ids in one box:** the remote and the local variable give different hashes (c72f97ccaaff and 509389e98af1). Using the remote one first is right. A program started without that variable would name a second session.
- **Shared:** a helper has its parent's hash (tried). `HPO_SEAT_ID` wins over the session's own id, so two Claude sessions started from a shell that holds it get one hash (tried).
- **Taken:** yes, through the setup file of point 1.
- **None:** `seats.py me` prints an empty line and exits 0, so a seat sees nothing, and the note does not say what to do. See note c.

**3. Is the end measurable, and who ends it?** The 48 hours, the 20 merges and the counts are. "Healthy" is a judgement, and no one is named. Suggested text: "The orchestrator ends it, in one line on #3394 that quotes `seats.py report`: 48 hours and 20 merges, with 0 `missing`, `none` and `unread` on commits made after the merge, and every `same` read and explained by number. The second pull request quotes that line."

**4. Fixer and reviewer as two helpers.** The report is right about the fact: one session gave both their orders and could edit both results, and nothing in git tells them apart. Calling them different would be wrong. But it is not the same as a writer who judges its own work, so it needs its own word. Smallest honest repair: a reviewer that runs as a helper writes `Seat: <hash> helper`, and the program answers `helper` in place of `same`. It is counted apart, is never `pass`, and does not hold up the end. It is the reviewer's own statement, inside the limit the note already gives.
`decision: owner`, needed before the second pull request and not before this one: does a review by a helper of the writer's session count?

**5. Which merge path does not ask?**

| path | who can use it | asks |
|---|---|---|
| `merge_train.py` `land` (4305), `merge_pr.sh` (675) | seats | yes, by the note |
| `.claude/workflows/web-fix-wave.js` (508) | seats | **no**, point 6 |
| GitHub's own button or a typed `gh pr merge` | owner, any seat with the right | only through `gate` |
| `merge_train.py` `sweep_bots` (2925), `nightly.yml` (1506), `selftest_absorb.py` (474), `ha_typing_bump.py` (807), `dependabot-automerge.yml` (128) | programs, for bot pull requests | only through `gate` |

`agy_cloud_admin_merge.py` is gone from main. `gate` answers `none` when it runs before the verdict. A verdict is a comment, and `ci.yml` starts on a review, not on a comment. So for the paths that rely on `gate`, the second pull request must say what makes `gate` ask again.

**6. What can go?** While it only reports, it prevents nothing, wherever it prints. `report` recounts every merge from GitHub, so the first pull request does not need its lines in `gate.py`, `merge_train.py` and `merge_pr.sh`. Move those three to the second pull request, where they refuse. That takes both hot files out of the first. The `cloud-setup.sh` row goes too (point 1). What stays: `seats.py`, the hook, the tools that set a name, the `Seat:` line, the daily count. The cost of the cut: the three calls are first tried when they already count, so the second pull request shows them on stored cases. I recommend it; it is not a condition.

## Notes for the fixer

a. A clean merge of main by the reviewer adds nothing of its own but reads `same`. Either the reviewer never merges main (say so in `fix-review.md`) or the daily count explains it by number.
Carry: R13-GATE-writer-reviewer
b. An outside contributor admitted by decision 0017 never has a hash, so once `missing` refuses, no such pull request can merge. The second pull request must treat the pull request's author as the writer there. None of the newest 100 pull requests comes from a fork.
Carry: R13-GATE-writer-reviewer
c. Without an id, `me` should exit with an error and say: "no session id: do not invent one; leave the `Seat:` line out and say so in the result". The session's own id should win over `HPO_SEAT_ID`.
Carry: R13-GATE-writer-reviewer
d. One comment can hold two verdicts (#5033, 02:09 on 31 December). The spike reads only the first `Seat:` line, so a writer in the second is missed (tried). Read them all.
Carry: R13-GATE-writer-reviewer
e. `Carried from` is typed by hand; no program on main writes it (#5037, #5041 and #5048 have it). A changed wording reads `missing`, never `pass`, which is the safe side. Put the wording in `fix-review.md` beside the `Seat:` line.
Carry: R13-GATE-writer-reviewer
f. `hpo-ledger[bot]` is not on the bot list.
Carry: dismissed: it pushes to main directly and has no pull request
g. The hook is part of the checkout, so a session on an old branch does not have it and its commits read `missing`. Count from the session's start, or expect these in the first days.
Carry: R13-GATE-writer-reviewer

## What was run

- `python3 -I spike/seats.py --self-test`, `me`, and `ask` for the six pull requests above
- `python3 -I harness/sequences.py <spike>`: output in `harness/sequences.out`; 4 of 15 differ from what I wanted (points and notes 2, a, b, f)
- `bash harness/freeze.sh <repo>`: the setup file read by a later session
- `python3 -I harness/plain_tvofi.py <spike> <pr>...`: 20 commits by plain `tvofi` in 10 recent merges, 3 of them merges
- a commit with `-c user.name=tvofi` under three environments; the hash formula in a helper
- searches of main for merge calls, and for tools that set or read a commit's name

**Not run:** `replay.py` and its three collectors (their output was read, not repeated), `names.sh`, the self-test of `update_pr.sh`, anything on a local machine, an Antigravity seat, and the other 21 live reads. That local seats start fixer and reviewer as helpers is from my brief, not measured. Whether this environment's setup was cached was not measured; the documentation says it can be.

Token count: not reported by this seat's harness.
