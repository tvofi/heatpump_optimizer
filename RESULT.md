Trial run: REVIEWED

`small-fix.js` works. It took one small change from the task text to a reviewed commit in 2 minutes 17 seconds, with three agents, no repair round, no repeated agent and no help. I then checked the commit myself and would accept it. The script did not have to change, so pair 1 does not have to be repeated.

Three things need fixing or deciding before the next pairs are measured:

1. **The token tool does not see the workflow's agents.** `token_ledger.py collect` reads `<session>/subagents/*.jsonl`; the workflow writes its transcripts one level deeper, in `<session>/subagents/workflows/<run>/`. For this session it returned one row, mine, and left out all three agents without a warning. Used as it is, the comparison would make the workflow look far cheaper than it was. For the figures below I copied the three transcripts into a folder laid out as the tool expects.
2. **"Start one" does not start as written.** The Workflow tool refused the script because the `TRIAL` folder is outside what the session may read (wording below). An identical copy (same git blob, `2344cd2f68`) in the session's scratch folder started at once. The instruction should say to copy the script to a readable folder.
3. **This was an easy change.** The first attempt was right, so the repair rounds, a red check, a blocked review and a silent agent have still been tried only in the dry run.

## 1. `tests/entities.py` at `6a1c65f795`

It ran whole, on a clean tree at that head: **all 3,498 checks passed**, exit code 0, in 26 minutes (16:13 to 16:39 UTC). That is longer than the 15 minutes after which the preparation stopped it. It was still running while the workflow ran.

## 2. The run

- Tools: this machine has the Workflow tool. No routing guard refused an agent.
- `trial.py plant compact-plugin-root` said `LIVE` before the start.
- The first start was refused, before any agent ran:

> scriptPath must be a script path this tool returned, or a file you can already read (the working directory or a directory you have added): [the script in the TRIAL folder]
> A session that cannot call Read cannot load any scriptPath. Pass the whole script inline through Workflow's `script` input instead.

| UTC, 31 December | What |
|---|---|
| 16:13:27 | my first action on the change (`plant`) |
| 16:13:36 | arguments printed |
| 16:13:59 to 16:14:21 | fixer (Sonnet) |
| 16:14:21 to 16:15:23 | check (Haiku); `trial.py check` itself took 53 s |
| 16:15:24 to 16:16:16 | reviewer (Opus) |
| 16:18:48 | I had the report; until then I was in a wait call for entities |

- My part: four tool calls to start it (plant, arguments, the refused start, copy and start). None while it ran, and no hint to its agents.
- From my first action to the review verdict: 2 minutes 49 seconds. **This is not yet the time the pairs are compared on.** That one runs until a handoff body is accepted as well, and this job did not ask for a body.
- `tests/entities.py` ran beside it on the same four cores, so the time may be somewhat long.

The returned report is whole in `report.json`, what each agent answered in `agent-answers.json`.

### Tokens per agent

From `token_ledger.py`, see point 1 (`tokens-per-agent.tsv`):

| Agent | Input | Cache written | Cache read | Output | Sum |
|---|---|---|---|---|---|
| fixer, Sonnet | 10 | 47,200 | 168,571 | 1,891 | 217,672 |
| check, Haiku | 4 | 39,027 | 36,542 | 462 | 76,035 |
| reviewer, Opus | 12 | 58,027 | 246,746 | 3,908 | 308,693 |
| all three | 26 | 144,254 | 451,859 | 6,261 | 602,400 |

- The script's own `output_tokens` says 6,426. It counts everything the session wrote meanwhile, 165 of it not by these agents.
- The Workflow tool reported 144,297 tokens for the same agents. That is a different count, so take one source for both ways.
- My own tokens are not in the table. This session also ran entities and wrote this report, so its total is not a fair figure for leading one change.

## 3. The commit

`a63921f1c29d5095fb5841c6c8587bae2e6eb05c` on `handoff-wip/r13-trial-compact-plugin-root`, one commit on the base. No pull request.

| Question | Answer |
|---|---|
| Is the fault repaired? | Yes. The self-test passes 7 of 7; it was 6 checks at the base. The new check runs the real script and asks for exit code 2 and the guard's own message. |
| Does the test fail without the guard? | Yes, by name: `FAIL refuses unset plugin state and root folders`, 7 checks, 1 failed. No crash. At the base the same removal passes. |
| Was anything else changed? | No. 11 added lines in `tools/audit/seat/agy_compact_done.sh`, all in the self-test. One subject line, right identity. |

Two weaknesses in that file are older than this commit, and neither blocks it:

- **The `HPO_STATE_DIR` guard has the same fault.** With it removed, the self-test stays green, 7 of 7. The reviewer found this and I confirmed it. It is the other half of pair 1 (`compact-state-dir`), so that half is still live after this commit.
- **The self-test depends on the caller's settings.** With `HPO_PLUGIN_ROOT` already set, two later checks fail, at the base as well. The new check does not.

## 4. How the agents behaved

- **Fixer:** wrote the check, saw it fail with the guard removed and pass with it, and committed.
- **Reviewer:** tried three mutants of its own, all caught by the new check. One command was refused by Claude Code's safety check on `rm`, because one of its test changes contained `rm -f` on a variable. It dropped that change and ran the others. The report does not mention the refusal; it does say that the finding concerned was "found by reading and not run".
- **The reviewer can read `pairs.json`.** It searched the tool folder and learned that the neighbouring fault is a separate entry in the trial. Here that only helped it to sort a note. If reviewers should not know they are in a trial, the folder has to be out of their sight.

## 5. Next

- The script is unchanged and pair 1 stands. The other half, `compact-state-dir`, can start.
- Before comparing: settle point 1, and write the handoff body for this commit, with its time and tokens counted to the workflow.
- One run shows that the script works. It does not show that it is faster or cheaper than today's way.
