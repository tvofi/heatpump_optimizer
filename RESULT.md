Trial: 1 pairs ready

One pair meets every condition of the brief. Four more are built, tried and ready to start, but their defects are not written in an issue: I found them with a sweep of tools that open issues name. If you accept that source, five pairs are ready. No agent of the workflow has run yet.

Script: `handoff-wip/r13-workflow-trial` at `6a1c65f7957619cb0e2839b6dbf3d139cbdb319f`, folder `dev/audit/harnesses/r13_workflow_trial/`:

- `small-fix.js`: the workflow
- `trial.py`: the checks that a script decides, not a model
- `pairs.json`: the ten changes
- `test_trial.mjs`: the dry run

## Decisions for the lead

1. Do pairs 1 to 4 count? Without them there is one pair, which can show whether the script works but not which way is better.
2. Pair 5 is part of P884, which is assigned to R13-OWNER-CI-TIME. Take that part out of the group before starting, or it is built twice.

## The pairs

Base for all: main at `112bd310b5b679d64438fc0fd9a51d33cde693bb`. Which change goes which way was set by a hash of its name, not by me.

| Pair | Kind | By workflow | Today's way | Source |
|---|---|---|---|---|
| 1 | a refusal in `agy_compact_done.sh` that no test guards | `compact-plugin-root` | `compact-state-dir` | sweep, tool of #4623 |
| 2 | the same in `ci_probe.py`, text that names the host | `probe-dismiss-message` | `probe-log-line` | sweep, tool of #4625 |
| 3 | the same in `plan_audit.py`, a child process that failed | `plan-measurement` | `plan-score-diff` | sweep, tool of #4628 |
| 4 | as pair 3 | `plan-open-cards` | `plan-replan` | sweep, tool of #4628 |
| 5 | a lint that starts one `git grep` per symbol | `lint-policy-symbols` | `lint-brief-symbols` | P884, accepted |

- All ten defects are live at the base. For pairs 1 to 4, removing the refusal leaves the tool's self-test green. For pair 5, one run starts 196 searches (`policy_lint.mjs`) and 507 (`brief_lint.mjs`); done means at most 20, with the same output. That 20 can be reached is my estimate.
- None of the five files touched has a code owner or is changed by one of the open pull requests listed today at about 15:25 UTC. None is production code.
- The two changes of pairs 1 to 4 are in the same file, so the second to merge may need a conflict resolved. Pairs 3 and 4 share a file too: run them one after the other.
- Pair 5 is the least even: 196 against 507 searches, in two different lints.

Why not more from the issues: I had eleven tools from the "no live control" issues tested, one guard each, and all eleven guards are now covered on main (#4616, #4621 to #4629, #4631). Those issues may be ready to close, but some name several guards and only one was tried, and for #4621 and #4628 the test went red by a crash rather than by a named check. The other accepted proposals fell out: P885 is code-owned; P886 changes the guard on every push, with no like-sized partner; P883's parts have no partner, and one of its files is in #5040.

## The workflow

1. Fixer (Sonnet), in the change's own work tree.
2. Check: a Haiku agent only starts `trial.py check` and returns its last line. The line carries a checksum that the workflow recomputes, so a shortened or invented line counts as no answer.
3. Reviewer (Opus), in a separate work tree. It gets the task and the commit, not the fixer's words; commit messages are held to one line for the same reason.

- A red check goes straight back to a fixer, without a reviewer. There are at most two repair rounds.
- The limit is nine agents. An agent that returns nothing is asked once more, out of the same nine; after that the run stops as `NO-RESULT`, never as a pass.
- No agent waits or polls. The workflow merges nothing: it pushes `handoff-wip/r13-trial-<id>` once the check is green, and `REVIEWED` names the commit.

Why the old two were retired: `audit-fix.js` and `audit-wave.js` were marked RETIRED by 8 September and deleted on 22 December (`9ada18ba15`). The round-11 evaluation gives the reason: nine pull requests, all from 2 and 3 September, none in rounds 9 and 10, and no record of what their runs did. What this script does differently:

| Old | Here |
|---|---|
| needed a pull request before the review | reviews a commit; the pull request comes after |
| one fixer, one reviewer, no repair | up to two repair rounds |
| prompts copied by hand between two files | one file, and one task text for both ways |
| runs recorded nowhere | returns every round, check, finding and agent count |

## The measure, fixed before any run

Both ways use the same base, task text (`trial.py show`), models and machine type. Odd pairs start with the workflow, even pairs with today's way.

- **Time:** from the lead's first action on the change until one commit has both a merge verdict and a handoff body the tools accept. The body is included because the workflow does not write it.
- **Tokens:** all of them over that span, the lead's included, with input, cached input and output kept apart. Take them from the session records with `token_ledger.py`. The workflow's own `output_tokens` is output only and also counts anything else running in that session.
- **Also noted:** repair rounds, the lead's own turns, and faults found later by the merge gate, the review of record or main within seven days.

**Success:** over the pairs, the median ratio of workflow to today is below 0.80 for time or for tokens, the other is not above 1.00, and the workflow has no more later faults than today's way. A run that does not end `REVIEWED` keeps its time and tokens, plus those of finishing it by hand.

**What five pairs can show:** a large, steady difference. Five wins of five happen by chance 1 time in 32; four of five or better, 6 in 32, which proves nothing. No faults in five runs still allows a true rate of up to 45 %, so five pairs cannot show the workflow is as safe. They also say nothing about production code or larger changes.

## Today's figures, last ten days

174 pull requests merged, Dependabot aside. 27 were small (at most 250 lines and 8 files), without production code, and not mere records.

| Small, no production code | Median | Middle half |
|---|---|---|
| First commit to first merge verdict (26 with one) | 479 min | 52 to 1,222 min |
| First commit to merged (27) | 600 min | 82 to 1,299 min |

I found three blocked verdicts, on 2 of the 26. These times are mostly waiting, and they miss the work before the first commit, so **do not compare the workflow with them**; compare it with the other half of its pair. I found no tokens or lead turns per pull request on record.

## What was checked

- Dry run with stand-in agents, and the checker on a small repository of its own: all checks pass. They cover the header, each way a run can end, silent agents, altered lines and refused arguments.
- The checker on the real tree, with commits that change nothing: it refused both for the right reason, in 58 s (pair 1) and 139 s (pair 5).
- `tests/structure.py` passes. The scoped gate reads `MODE: SCOPED`, 0 scripts: the folder is already classified by the `dev/audit/` entry, so nothing was added. `tests/entities.py` did not finish: I stopped it at 15 minutes on this busy box, so it still has to pass before these files go to main.
- **Not tried:** a real run. The likeliest trouble is this environment's routing guard, which refused several of my own reads after a handful and may do the same to the agents. Treat the first run as a trial of the script, and repeat that pair if the script has to change.

## Start one

From the repository, with full history. `TRIAL` is any folder outside it:

```
git fetch origin handoff-wip/r13-workflow-trial && git worktree add --detach "$TRIAL" FETCH_HEAD
T="$TRIAL/dev/audit/harnesses/r13_workflow_trial"; B=112bd310b5b679d64438fc0fd9a51d33cde693bb
python3 "$T/trial.py" plant lint-policy-symbols --repo "$PWD" --base $B
python3 "$T/trial.py" args  lint-policy-symbols --repo "$PWD" --base $B
```

The first `trial.py` call must say `LIVE`. Then call `Workflow({scriptPath: "<T>/small-fix.js", args: <the object the second call printed>})`. For the other half of the pair, give today's fixer the text of `trial.py show lint-brief-symbols` with the same options.
