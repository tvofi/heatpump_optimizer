CLOUD FIXER seat for PR #4154 of tvofi/heatpump_optimizer, at head 52c6609f844e1d801e82fce9218dab6e964d6fbb. Never send push notifications. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-d12-tank-ambient-entity-4154-conflict3
Fetch 52c6609f844e1d801e82fce9218dab6e964d6fbb for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-conflict3 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-d12-tank-ambient-entity-4154-conflict3, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-conflict3, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-d12-tank-ambient-entity-4154-conflict3, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-d12-tank-ambient-entity-4154-conflict3 <body.md>`, which pushes refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-conflict3; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-conflict3`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-d12-tank-ambient-entity-4154-conflict3 names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-conflict3 and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-conflict3 and refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-conflict3-body.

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
# Task: PR #4154 (R11-D12-tank-ambient-entity) is DIRTY at head 52c6609f: GitHub reports a content conflict with main in tests/structure_budgets.json

Merge origin/main into the live head 52c6609f844e1d801e82fce9218dab6e964d6fbb, with the repository's merge drivers. Run `python3 tools/ci/merge_main.py`, or `git merge origin/main` once the ledger-merge drivers are configured. A local merge-tree with the drivers resolves both tests/structure_budgets.json and tests/closures.json. The structure_budgets resolution it printed:
- class_excess_loc 16929
- max_class_loc 7582
- module_excess_loc 21493

Rules for the resolution:
- Re-run `python3 tests/structure.py` at the merged head and record what it measures. A budget may only move down against origin/main's recorded value.
- If a metric would sit above main's own value, that is a raise. It needs the owner's confirmation before push, so do not push it: stop and write BLOCKED.md with the numbers.
- Re-derive nothing else. Change no production code. This is a conflict-only merge.
- Run a scoped prepr only (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1); CI is the authority.

Not owed: `governance / instrument-self-tests` (owner-only canary; self-tests outside tools/audit/seat/) is main's D5 cap red, cured by hotfix #4209. Name it in `## Red checks`; do not repair it. `tests / nightly-status` and guard_pins 'Buffer tank: 35 L' are main's.

Push the merge to handoff/r11-d12-tank-ambient-entity-4154-conflict3, and the body through body_push.sh under the same topic. The body is the PR's current body plus a `## Merge` note naming the conflict and its resolution. Do not open or edit the PR. Push refs only through bus.sh.
