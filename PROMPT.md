CLOUD FIXER seat for PR #4208 of tvofi/heatpump_optimizer, at head 27876fec6b450e7e2d315907ada6e538b5b92228. Never send push notifications. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-nightly-cold-rank-p1-4208-red
Fetch 27876fec6b450e7e2d315907ada6e538b5b92228 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-nightly-cold-rank-p1-4208-red before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-nightly-cold-rank-p1-4208-red, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-nightly-cold-rank-p1-4208-red, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-nightly-cold-rank-p1-4208-red, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-nightly-cold-rank-p1-4208-red <body.md>`, which pushes refs/heads/handoff-body/r11-nightly-cold-rank-p1-4208-red; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-nightly-cold-rank-p1-4208-red`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-nightly-cold-rank-p1-4208-red names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-nightly-cold-rank-p1-4208-red and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-nightly-cold-rank-p1-4208-red and refs/heads/handoff-wip/r11-nightly-cold-rank-p1-4208-red-body.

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
PR #4208 (R11-NIGHTLY-COLD-RANK P1, CP), branch fix/r11-nightly-cold-rank-p1, head 27876fec6b450e7e2d315907ada6e538b5b92228. An opus reviewer (r11-rev-4208, nonce c30b1c71) is in flight at 27876fec. This head's required gate is red, so it comes back to you first.

The owed red is tests / fast (3.14, 2/4), run 48421408547, job 148730259256. `python3 tests/case_select.py run tests/entities.py --sample` FAILED after 628 s:
- "FAIL tests/features.py keeps the freeze ... [lines: tests/features.py has 106257 lines, above the 106256 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` ...]".
- The three null-control FAILs (seam home, copy, copy aliases) carry the same `lines` refusal. They should clear with it.

This PR edits tests/features.py, tests/features_model.py and tests/features_frozen_budgets.json, so the growth is the PR's own. Fix it by improving code, not by raising `lines`:
- net the one line out of tests/features.py, or
- move the test this PR added into its seam script (tests/features_model.py, or the seam the freeze names).
A raise in features_frozen_budgets.json is a budget raise, so it needs the owner's approval and a `## Raise justification`. Do not take that path without asking through your inbox.

The "AttributeError: 'FakeCoordinator' object has no attribute 'entry'" lines in the log are logged warnings from a boost-state persist fixture ("Could not persist boost state"). Check whether this head introduces them: compare against origin/main. Fix them only if they are this PR's.

Not owed:
- governance / instrument-self-tests (owner ruling about 22:45Z);
- tests / nightly-status (#4183, main's known red);
- the tests / fast (3.14, 4/4) structure.py "IMPROVED AND NOT YET RECORDED" row class_excess_loc, which is main's and is being re-recorded on main by a hotfix. Record nothing for it.

Run a scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1), plus the pre-handoff mutation pin and the sentence check. Hand off at handoff/r11-nightly-cold-rank-p1-4208-red, with `## Head` naming the full sha. The delta reviewer reviews from 27876fec.
