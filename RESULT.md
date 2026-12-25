# Stale, orphaned and dead documents (audit-r12-stateless-docs)

Base: main `ab7f45c2ad693af71ac60614e56cfc76a5e91581`. Read-only: nothing was edited, deleted or proposed as a pull request.

**Answer.** Yes. Very little is dead: 237 lines and 11 pictures. The larger problem is finished history that sits in living places and reads as current, above all the handover, the rulings, three design plans and the round state folders.

`TABLE.tsv` holds one row for each of 4,853 files: path, lines, last change, citations, verdict, action and reason.

## Verdicts

| verdict | files |
|---|---|
| archive | 4342 |
| standing | 417 |
| archive posing as current | 29 |
| dead | 16 |
| (other job) | 10 |
| rule tied to a round | 10 |
| stale | 6 |
| archive; status line outdated | 5 |
| stale (one line) | 4 |
| orphan | 4 |
| rule tied to a transition | 2 |
| rule tied to a round (two lines) | 1 |
| standing; dated condition | 1 |
| rule tied to a named proposal | 1 |
| stale path | 1 |
| rule tied to a round; stale path | 1 |
| stale once the Cursor copy goes | 1 |
| spent (part) | 1 |
| history inside a standing page | 1 |

## The ten largest cuts, in lines

"Move" means to `dev/archive/`, text unchanged. Only row 6 deletes anything.

| # | what | lines | action |
|---|---|---|---|
| 1 | `docs/design/2026-09-05-*`: three designs and their build plans | 2,798 | move (R2) |
| 2 | `dev/programme/round9`, `round10`, `round11`: 12 state documents | 1,689 | move or mark (R5) |
| 3 | `HANDOVER.md` lines 27-873 and 1542-1649 | 955 | move, after sorting what is still owed (R1) |
| 4 | `tools/audit/archscore/ABOUT.md` lines 89-539 | 451 | move, except one table (R2b) |
| 5 | `RULINGS.md`: spent, superseded and duplicated entries | about 247 | move or promote (R3) |
| 6 | `.claude/workflows/web-decomp-stage.js` | 192 | delete (R7) |
| 7 | `.claude/workflows/wave-3l-groups.json` | 176 | move (R5) |
| 8 | `HANDOVER.md` lines 1194-1363: traps of round 10's last days | 170 | check each, then move (R1) |
| 9 | five carry files whose issues are closed | 133 | move, after sorting each carry (R5) |
| 10 | `dev/audit/README.md` lines 57-62, 101-150, 290-303 | 70 | move (R4) |

Not in the list: `dev/programme/plan-2026-09-open-issues.md` (2,297 lines). It is archive and stays; only its label is wrong (R6).

## Decisions for tvofi

- **Q1. Is Antigravity still in use?** Nine `agy_*` scripts in `tools/audit/seat/` (3,668 lines), their pages, `.agents/` and `tools/policy/agy_hook_bridge.py` exist only for it. They are not Cursor tools and were changed on 23 December, so I marked them standing. If it is no longer used, this becomes the largest real deletion.
- **Q2. Move or mark the archive that poses as current?** I recommend moving it: a folder name cannot be overlooked, and a header changes the text.

**Cursor:** no seat instrument exists only for Cursor sessions. Command: `git grep -nE '\bCursor\b|\.cursor' -- tools`. The hits are the rules generator, the lints, and guards that refuse a Cursor signature in a commit; those guards should stay. Removing the Cursor copy also needs edits to `orchestrator.md` lines 13, 192, 210 and 218, `root-cause.md` line 10, `web-fix-wave.js` line 420, and `CLAUDE.md` and `AGENTS.md`.

## Findings

### R1. The handover describes round 10's end and round 11's start
- Line 21 addresses "the round-11 orchestrator". Its `updated-for:` commit is from 2026-12-04, 490 first-parent merges behind (`git rev-list --count --first-parent 2a16b5437b..ab7f45c2ad`).
- Lines 12-13 say "#201 stays open". It closed on 2026-12-20 (`gh api repos/tvofi/heatpump_optimizer/issues/201`). Lines 966-969 still send a reader to #201 for the mandate.
- Lines 700-765 hold rulings "until R11-PRE-RULINGS-FILE merges". That group is `done`.
- **Lost if cut carelessly:** line 1546 onwards says the release rule had no group, carry or pull request when written. Give each owed item an owner first.
- **Needs a home first:** never use `git stash`, never kill by name pattern, and set the commit author in the environment (lines 883-886, 955-958). A search of `CLAUDE.md`, roles, rules, rulings and instrument pages finds none of the three.
- Keep the file: `tests/entities.py` requires exactly one handover.

### R2. Three design folders for September features
- They have no status line, and `dev/audit/config/scopes.json` line 10 already calls them "dated design records of shipped features".
- Readers: `tests/layout.json`, and a path used as test input at `tests/entities.py:41114`. Both need an edit with the move.
- One check first: I did not confirm that the away-toggle design was built in full.
- The two November designs stay. `duty_switch.py:3` cites one; the other records outside contribution #3529.

### R2b. The architecture score page
- Lines 89-539 tell how each counter came to be. The first 88 lines and the end describe how it works.
- **Keep the reach table:** `tests/arch_score.py:1369` compares it with the code. `calibrate.py`, `cases.py` and `shapes.py` also point at sections by name.
- `PRE-STUDY.md`, cited at line 520, is not in the tree.

### R3. The rulings file
- Its own purpose text says it should shrink. By bullet lines: 196 current, 136 spent, 62 superseded, 49 already in policy, 26 permanent rules with no policy home, 2 unread. One worker's classification; I read the file but did not re-count.
- Whole sections to move: lines 110-155 (round 11), 419-447 (its readiness group is `done` in the round-12 roster) and 448-543 (superseded).
- **Permanent rules to promote, not cut:** a denial is never laundered through the mandate (38), no more CI capacity (186), never close a re-routed pull request (208, 287), extra care on code security in outside pull requests (338), no session footers (388), migration script or clear release notes (414).
- Lines 233-239 and 242-244 state the same drain order twice. Lines 465-467 say there is no standing merge seat; `orchestrator.md:97` says there is.

### R4. The audit playbook
- Line 29 enters a round from "the final state comment on #201", which is closed. It should be #3394.
- Line 33 names the retired `standing-roster.md` as a phase's contract.
- Line 160 says round 11's roster rides `audit-r10-roster`; `handoff/audit-r12-roster` is the live one.
- Lines 64 and 84 are headed by round 10 and v10.0.0, but the rules below them (context rotation, production share) read as still in force. Remove the round and version, keep the rules.

### R5. Finished state in living folders
- **Round folders:** none says it is closed. `tests/layout.json:81-83` and `tools/audit/seat/closeout.py:239` name the location. `round11/phases.json` goes with them.
- **Carries:** #1645, #3529, #3885 and #4239 (`dev/programme/carries/`) and #1921 (`.claude/workflows/`) are closed. `dev/archive/README.md` files such carries in the archive. They hold nine carries plus #1921's own; the five on #3885 were written as open work, so rule on each first. `tests/doc_claims.py:646` cites `carry-1645.json` in a comment, and closure tables list it.
- **`wave-3l-groups.json`:** all its issues are closed. The archive's README keeps it out because one group is blocked; that one, #457, closed on 2026-09-06.

### R6. "The plan of record"
- `dev/README.md:46` calls the September plan "the plan of record". It was last edited on 2026-11-18, and its worklist is of 3 September.
- `record_row.py`, `orchestrator_tick.py` and `tests/delivery_status.py` hold its path. Fix the label and leave the file where it is.

### R7. Dead: deletion, with proof
All are still held by `ab7f45c2ad69`, the last commit to name when they go.

| file | proof | lost |
|---|---|---|
| `.claude/workflows/web-decomp-stage.js` (192) | serves only #193, closed 2026-09-10; the round-12 yardstick found 0 local runs since 2026-11-15, cloud runs unread. `tests/closure.py:1006` lists it and needs an edit | nothing; the method stays in git |
| `codeql-triage-poll.sh` (27) and its page (5) | waits for the alerts of #1769, closed 2026-09-29; no script or workflow calls it | nothing |
| eight `docs/img/brand/` pictures: lockups, marks, tiles (69 kB) | no page shows them and no script or test reads them by name; still published by `pages.yml:138` | the vector logos. If tvofi wants the masters, keep these |
| `banner.svg`, `how-it-works.svg`, `how-it-works-dark.svg` in `docs/img/readme/` (714 kB) | pages show only the PNG; `make_readme_figures.py:161` writes the SVG on the way to it | nothing; the script makes them again. Have it write them to a temporary folder |

### R8. Two retired role files
`standing-tick.md` (6) and `standing-roster.md` (7) hold only a retirement notice. Deleting them needs edits to `CLAUDE.md:124`, `dev/audit/README.md:33`, `HANDOVER.md:892` and `policy_budgets.json`. `tests/entities.py:50389` also lists both names.

### R9. Decision records: rules that stand nowhere else
Do not archive these as mere history. A keyword search of the policy files found no other statement of:
- 0009:123 the approver is never the author; 0011:21 a verdict never posts as an author App
- 0013:252-283 how a mandate must be worded, that an edited one grants nothing, and that it never overrules the owner
- 0016:20-35 a major version is a closed audit round
- 0017:33-124 nothing is pushed to or merged on another user's fork
- 0003, 0004 how to write a check that cannot pass empty; 0018:296-494 how the objective is judged

The search was by key terms, so read each before promoting it.

### R10. Rules tied to a round, a version or a finished group
| where | words | change |
|---|---|---|
| `CLAUDE.md:118`, `architect-planner.md:3`, `orchestrator.md:55` | "from round 11" | drop |
| `proposal-triage.md:28` | exempts two `R11-PRE-*` groups, both done | name the scripts, or drop |
| `delivery-status-tracking.md:13` | "until R10-FLY-STAMP-FLUSH-COST retires them" | the group is done, yet the rows are still written and read: state that |
| `ci-autofix.md:76`, `ci.yml:254`, `tests.yml:171` | "until M-3" | no rule defines M-3 |
| `fix-review.md:133` | "P-R11-SELFTEST-ABSORB" | name the pull request it means |
| decision 0018:5 | gates "from round 12" | it gates now |
| `D6`, `D8`, `D11`, `D13`, `D16`, `D17` | round 5, 10 and 11 instructions | restate or drop; lines in the table |
| `ROADMAP.md:22`, a user page | "planned in round 11" | restate |

### R11. Single wrong lines
- `orchestrator.md:73` and `fixer.md:99` point to `docs/decisions/`; the folder is `dev/governance/decisions/`.
- `.github/CODEOWNERS` lines 44, 45, 46, 48, 80 and 88 protect paths that no longer exist. The files' new homes were not checked for an owner line.
- `docs/how-it-works.md:1647` sends users to the archive for "the open findings"; the archive says it is not a worklist.
- `dev/README.md:51` lists `designs/`, absent on main. `beatd.py.md:19` calls a tracked file absent. `dev/archive/README.md` names two moved files by their old paths. `.agents/skills/policy-rules/SKILL.md:21` names an absent README.

## How it was measured, and its limits
- `inventory.py` lists the documents, dates and citations; `verdicts.py` applies the verdicts. For one file: `git grep -lF <file name>` and `git log -1 --first-parent --format='%h %cs' -- <file>`.
- `living_citers` leaves out archives, delivery and triage records, rosters and closure tables. Files that share a name (`README.md`, `REPORT.md`, `design.md`) count only citations by path. The count is by name, so it can include a mention that is not a reference.
- **Verdicts are by rule, not by reading every file.** The 4,300-odd archive rows were classed by folder, as the owner ordered. Most rows marked "standing, in use" rest on a citation or a known reader.
- Policy, dimension, decision, handover and playbook files were read in full by worker seats. I checked the lines quoted here against the tree, except where a finding says otherwise.
- The instruments worker had not reported when this was published. Its question was answered by script instead: every page has its instrument, and `autofix_statuses.sh` and `nightly_ha_local.sh` have no caller, so are orphans to keep unless nobody runs them by hand.
