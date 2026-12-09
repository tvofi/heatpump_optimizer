CLOUD FIXER seat for PR #4202 of tvofi/heatpump_optimizer, at head ba7039eb5e59fec214e248be8c96bb8ec28eadca. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-outside-hybrid-source-p2-red
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop by your role's stop channel, stated below, holding its line, and start no work. Heavy work may still run in the background, with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch ba7039eb5e59fec214e248be8c96bb8ec28eadca for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-outside-hybrid-source-p2-red before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-outside-hybrid-source-p2-red, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-outside-hybrid-source-p2-red, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-outside-hybrid-source-p2-red, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p2-red <body.md>`, which pushes refs/heads/handoff-body/r11-outside-hybrid-source-p2-red; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-outside-hybrid-source-p2-red`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-outside-hybrid-source-p2-red names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-outside-hybrid-source-p2-red and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output. A diff under `custom_components/` is checked under every kernel CI draws, not only the pinned one: run its killing checks with `bash tools/audit/seat/cloud-setup.sh --kernels <command>` and read its `red on` list. Never end your turn on a wait handed to a background task or subagent: wait in the foreground, bounded, re-checking the condition, and push a ref (your return or your stop channel) before the session can end.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-outside-hybrid-source-p2-red and refs/heads/handoff-wip/r11-outside-hybrid-source-p2-red-body. Never work around a hook or a refusal; stop by your role's stop channel.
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

## Task: PR #4202 (outside, R11-OUTSIDE-HYBRID-SOURCE-P2, parts 2 and E) — repair the reds introduced at ba7039eb

Start from the PR head `ba7039eb5e59fec214e248be8c96bb8ec28eadca`. The design is approved at `design/r11-outside-hybrid-source-p2` 558aa60a.

### Red 1: `tests / fast (3.14, 2/4)`, job 148423816903

This red was introduced by this diff. `tests/features_plan.py` fails with:

```
FAIL part 2: the fuel is never in predicted_cost, which stays the electricity the plan buys (#4001)  [fuel 0.0 predicted 4.95262834301267]
```

- Find why the check reads fuel 0.0 at this head, from the design's part 2 and the check itself. There are three possibilities, and each has its own fix:
  - The fuel is never booked: fix the production code.
  - The check's fixture never reaches a priced source: fix the check, keeping its claim.
  - The check reads the wrong field.
- Do not weaken the claim. A failing test comes first, then a mutation proof and a null control.

### Red 2: `tests / mutation`, job 148422079481

The log reads `MUTATION TABLE REFUSED -- 707 unpinned site(s) against 678 at the ratchet base d6da72aa8c, 31 of them added by this diff`.

- Treat each added site the way `ci-autofix.md` and `tools/audit/seat/mutant_run.py` describe. A site the suite kills goes under `## Mutation proof` with its PROOF line, or is left for mutation-autofix to pin.
- A site the suite does not kill gets the test that kills it. A survivor on an added production line is a real gap.
- Do not hand-write pins that autofix would write.

### Not owed by this diff

Answer each of these in `## Red checks`; do not fix them.

- `tests / replay`, `owner-2026-10-30-away.json: cycle_cost` at 604.6 against a budget of 589.7. This is main's slow-lane red, which #4183 repairs.
- `tests / nightly-status`. This is main's red.
- `budget-raise-gate`. Keep the body's `## Raise justification` with its `Architecture score: dS` line; approval at the head comes later.

### The in-flight review

A fix reviewer is reviewing ba7039eb now. Before you hand off, read `verdict/4202`. If a verdict for ba7039eb has landed, fold every finding in its `## Block` into this repair, and name each one in the body.

### Rules

- This is an outside PR. Never write to the contributor's fork.
- Push code to `handoff/r11-outside-hybrid-source-p2-red`. Push the body through `body_push.sh` with topic `r11-outside-hybrid-source-p2-red`.
- Run a scoped prepr only (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` when the delta cannot reach them), plus `tests/features_plan.py`. CI is the authority.
- Do not open or edit the PR. Push refs only through `bus.sh`.
