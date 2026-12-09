CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-main-selftest-timeout, at head d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-main-selftest-timeout
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop by your role's stop channel, stated below, holding its line, and start no work. Heavy work may still run in the background, with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-main-selftest-timeout before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-main-selftest-timeout, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-main-selftest-timeout, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-main-selftest-timeout, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-main-selftest-timeout <body.md>`, which pushes refs/heads/handoff-body/r11-main-selftest-timeout; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-main-selftest-timeout`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-main-selftest-timeout names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-main-selftest-timeout and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output. A diff under `custom_components/` is checked under every kernel CI draws, not only the pinned one: run its killing checks with `bash tools/audit/seat/cloud-setup.sh --kernels <command>` and read its `red on` list. Never end your turn on a wait handed to a background task or subagent: wait in the foreground, bounded, re-checking the condition, and push a ref (your return or your stop channel) before the session can end.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-main-selftest-timeout and refs/heads/handoff-wip/r11-main-selftest-timeout-body. Never work around a hook or a refusal; stop by your role's stop channel.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
STANDING TERMS (identical for every repair seat this round; the per-PR task follows the line PER-PR TASK).
- Contract: dev/governance/roles/fixer.md and CLAUDE.md at origin/main bind you; read both first. Mandate 6893738184 (scope all) is in force.
- Identity: git user.name tvofi, user.email 70032254+tvofi@users.noreply.github.com. You push refs only (handoff/<topic>, handoff-wip/<topic>, handoff-body/<topic> via tools/audit/seat/handoff_push.sh / body_push.sh / bus.sh); never open, edit, close or merge a pull request, never post a comment, never touch the merge train, a ruleset or an approval.
- Start from the PR's live head, not from main: fetch it, then merge origin/main with tools/audit/seat/remerge_main.sh when the task names a conflict or a stale tree. A conflict resolution keeps both sides' intent; never delete working functionality to make a merge or a check pass.
- Budgets: never loosen a *_budgets.json cap quietly. If only a raise is sound, record the payments tried and the archscore dS in the body's `## Raise justification` (CLAUDE.md rule 2, mandate scope all).
- Golden fixtures are claimed, not re-recorded (CLAUDE.md rule 3). Never touch VERSION, the manifest version or RELEASE_NOTES headings.
- If tests/closures.json moves, re-derive with ./tests/derive_closures.sh --single <script> only; never a full derive.
- Proof: scoped prepr (GATE_SCOPE=auto) is enough; CI is the authority. Null control for every claim: the PR's own tests and main's tests both pass at the tree you hand off.
- Body: update the PR body so it names every red check under `Red checks` and every finding item has a valid `Carry:`; push it with body_push.sh under the same topic as the code.
- Comms: heartbeat a handoff-wip/<topic> push at least every 45 min while working; if re-fired, resume from the refs a previous seat left under your topic.
- Hand off: push handoff/<topic> + handoff-body/<topic>, then stop. Report the handoff sha, the files resolved and the checks you ran in your final message.

PER-PR TASK

## Task: main-red hotfix -- `governance / instrument-self-tests` cancelled at its push timeout

Main is red on `governance / instrument-self-tests`. The job is 148278917780 in CI run 48296399123, on the push of `d6da72aa8c`.

### What the job record shows

Read this from `gh api repos/tvofi/heatpump_optimizer/actions/jobs/148278917780`.

- The job started at 12:04:29Z and was cancelled at 14:04:31Z, 120 minutes later.
- Every step reports `success`. The last step finished at 14:04:27Z.
- `.github/workflows/governance.yml:326` sets `timeout-minutes: ${{ github.event_name == 'push' && 120 || 45 }}`.
- The job therefore ran past its push timeout and was cancelled, not failed by any self-test.
- The previous main push run, 48291950859 at `f2a3169d`, is also `cancelled`. Read its job to see whether it is the same overrun.

The longest steps, in seconds:

| seconds | step |
|---|---|
| 984 | Show the self-tests outside tools/audit/seat/ refusing their own fixtures |
| 678 | Refuse a corpus or record-mode check that survives its own deletion |
| 473 | Show the corpus mirror pausing at its cursor under a rate limit and resuming exactly |
| 456 | Show the cloud relay refusing its own fixtures |
| 388 | Show the verdict bus refusing its own fixtures |

This is not the `owner_only_channel` "FAIL SCOPES null" failure on #4153's head `c9ff4baa`. That one is a failed step, which the bus classified as introduced by that PR. Here no step failed.

### Do

1. Confirm the cause from the job records of both main runs. Establish whether the step timings grew from an earlier green main push, and name which step grew.
2. Make the root fix. Prefer cutting the step that grew, or sharding the job, so that a push run finishes well inside its budget.
   - Raising `timeout-minutes` is allowed only with a measured margin and the reason stated.
   - Do not delete working self-tests to fit the budget.
3. Keep the change to CI tooling (`.github/`, `tools/ci/`, the self-test runner). Touch no production code.
4. Run prepr scoped only: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`. CI is the authority.
5. Hand off on `handoff/<topic>` with the body, as usual.
6. If you find a cheaper detector for "a job exceeds its timeout budget", name it in the body. Otherwise state that none exists.
