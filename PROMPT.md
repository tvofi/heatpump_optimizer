CLOUD FIXER seat for PR #4201 of tvofi/heatpump_optimizer, at head 3158ce28f62b7da82ac1b79367c19aa862d96b21. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-outside-thermal-price-4201-red
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop by your role's stop channel, stated below, holding its line, and start no work. Heavy work may still run in the background, with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch 3158ce28f62b7da82ac1b79367c19aa862d96b21 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-outside-thermal-price-4201-red before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-outside-thermal-price-4201-red, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-outside-thermal-price-4201-red, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-outside-thermal-price-4201-red, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-outside-thermal-price-4201-red <body.md>`, which pushes refs/heads/handoff-body/r11-outside-thermal-price-4201-red; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-outside-thermal-price-4201-red`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-outside-thermal-price-4201-red names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-outside-thermal-price-4201-red and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output. A diff under `custom_components/` is checked under every kernel CI draws, not only the pinned one: run its killing checks with `bash tools/audit/seat/cloud-setup.sh --kernels <command>` and read its `red on` list. Never end your turn on a wait handed to a background task or subagent: wait in the foreground, bounded, re-checking the condition, and push a ref (your return or your stop channel) before the session can end.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-outside-thermal-price-4201-red and refs/heads/handoff-wip/r11-outside-thermal-price-4201-red-body. Never work around a hook or a refusal; stop by your role's stop channel.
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

## Task: PR #4201 (outside, R11-OUTSIDE-THERMAL-PRICE): repair the two introduced reds at 3158ce28

Start from the PR head `3158ce28f62b7da82ac1b79367c19aa862d96b21`. CI run 48329905255 judged it.

### Red 1 -- `tests / browser`, job 148402658834

```
FAIL  P40 every committed card page figure has the size and structure of the page this card draws
      plan-dark.png: structure b63a120078610a64 committed, beba38c443f3c49a drawn; plan-light.png: ... ;
      plan-why-dark.png: structure 20d409d2706e0094 committed, 3fdaa80599373e68 drawn; plan-why-light.png: ...
```

- The PR changes what the card's plan page draws: the thermal price series on the price panel. The committed page figures no longer match it.
- Re-record the affected figures with the repository's own figure recorder, the one P40's null control names. Commit them.
- Confirm P40 is green locally.
- If the figures belong to the docs-screenshots group rather than this PR, say so in the body's `## Red checks` with the reason, and name the cheaper detector. This PR's carry write to R11-DOCS-SCREENSHOTS-CARD was refused (rc 2) earlier today.

### Red 2 -- `tests / mutation`, job 148397057886

- The cause is 16 `ADDED UNPINNED` sites, in `heat_price.py` and `coordinator.py:4863`.
- Per `ci-autofix.md`, `mutation-autofix` pins a site the suite kills, so do not hand-write pins it would write.
- Instead, check each site with `tools/audit/seat/mutant_run.py` against the suite:
  - **A site the suite kills:** list it under `## Mutation proof` with its PROOF line.
  - **A site the suite does not kill:** write the test that kills it, failing test first. A survivor on an added production line is a real gap.
- Answer `tests / mutation` in `## Red checks` with the result.

### If the run adds reds

Run 48329905255 was still in progress when this brief was written. Read the run again at your start. For any further red, either repair it or answer it in `## Red checks`. `tests / nightly-status` is main's known red, owned by #4183; answer it, do not fix it.

### Rules

- **Outside PR.** Never write to the contributor's fork. Push code to `handoff/r11-outside-thermal-price-4201-red`. Push the body through `body_push.sh` with topic `r11-outside-thermal-price-4201-red`.
- **Prepr.** Run a scoped prepr: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` when the delta cannot reach those steps. Run the browser check locally for P40. CI is the authority.
- **Refs and the PR.** Do not open or edit the PR. Push refs only through `bus.sh`.
