CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-hotfix-selftest-scopes-pair, at head 12c3eaaad88b7e2aff3611950c2d1221aa88ada9. Never send push notifications. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-hotfix-selftest-scopes-pair
Fetch 12c3eaaad88b7e2aff3611950c2d1221aa88ada9 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-hotfix-selftest-scopes-pair before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-hotfix-selftest-scopes-pair, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-hotfix-selftest-scopes-pair, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-hotfix-selftest-scopes-pair, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-hotfix-selftest-scopes-pair <body.md>`, which pushes refs/heads/handoff-body/r11-hotfix-selftest-scopes-pair; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-hotfix-selftest-scopes-pair`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-hotfix-selftest-scopes-pair names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-hotfix-selftest-scopes-pair and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-hotfix-selftest-scopes-pair and refs/heads/handoff-wip/r11-hotfix-selftest-scopes-pair-body.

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
- Before handoff (coordinator, 2026-12-09 20:45Z; first-pass yield 0.58 against the 0.6 bar): run `python3 tests/mutation_table.py --pin-killed --base origin/main` and the 40-word sentence check on tests/features_plan.py (tests/doc_claims.py's comment ratchet), and commit what they pin or shorten.
- Hand off: push handoff/<topic> + handoff-body/<topic>, then stop. Report the handoff sha, the files resolved and the checks you ran in your final message.

PER-PR TASK

## TASK: R11-HOTFIX-SELFTEST-SCOPES-PAIR (hotfix, critical path, main-wide red)

Group R11-HOTFIX-SELFTEST-SCOPES-PAIR. Base: origin/main at 12c3eaaad88b7e2aff3611950c2d1221aa88ada9 or later; branch fix/r11-hotfix-selftest-scopes-pair; topic r11-hotfix-selftest-scopes-pair. Opus, cloud. Hotfix rules: run prepr with PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 only; CI is the authority.

What is red. The `governance / instrument-self-tests` job is red on main and on every open PR. The failure is identical on all of them, for example #4148 1dfd1b9a, CI run 48478172450 dispatched against base=main at 06:05Z, job 148924980094. Two arms fail.

1. The check_scopes shape arm. The scope self-test prints `FAIL SCOPES null: the planned shape (five seats over four steps and five sources, an empty file universe, owner_only) passes check_scopes`, then `RESULT arms=48 failed=1`. The arm's null control expects check_scopes to accept that planned shape, and on current main it refuses it.
2. The audit-scope self-test prints `SELF-TEST FAILED (accepted: owned twice False, unowned False; ...)` with evaluation arms `--open-cards rc=2 ... unmarked rc=1 ['UNMARKED C2', 'UNMARKED C3']`.

For each arm:
(a) Reproduce it locally on origin/main, and write the failing test or the exact command and output first.
(b) Name the root cause: the commit on main that changed `dev/audit/config/scopes.json`, check_scopes, or the card or arm inputs so the arm now reads differently. Candidates include the scopes.json edits of #4193, #4209, #4138 and #4195; measure, do not guess.
(c) State why #4209 (d30c3c1c, "hotfix-d5-s10-recut") did not cure it. The pre-#4209 red was a related pair, and this one persists after #4209.
(d) Fix the cause architecturally, in the instrument or the data, without weakening either arm.
(e) Prove it with a mutation, re-breaking the cause, and a null control: the arm still refuses a planted bad shape.
Re-run `governance / instrument-self-tests` locally with the job's own command line, read from .github/workflows.

Do not touch VERSION or claim files. No budget raise.

Privacy, binding. The PR title, body and commit messages describe these only as instrument self-test failures: the scope shape arm and the audit-scope card arm. Do not describe, quote or characterise any owner-only or security-and-privacy dimension, its purpose, its seats or its findings anywhere pushed. If the root cause itself involves such content, stop and report it in your BLOCKED note as "owner-only, needs owner", without details.

Hand off by the normal fixer path (handoff ref plus body_push). Dispatch opens the PR as critical path, at the front of every queue.
