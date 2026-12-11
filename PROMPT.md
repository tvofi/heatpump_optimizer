CLOUD FIXER seat for PR #4226 of tvofi/heatpump_optimizer, at head 83b46847f888701361375f281b0da48905aa514e. Never send push notifications. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-d12-meter-standby-residual-4226-min0
Fetch 83b46847f888701361375f281b0da48905aa514e for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-d12-meter-standby-residual-4226-min0 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-d12-meter-standby-residual-4226-min0, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-d12-meter-standby-residual-4226-min0, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-d12-meter-standby-residual-4226-min0, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-d12-meter-standby-residual-4226-min0 <body.md>`, which pushes refs/heads/handoff-body/r11-d12-meter-standby-residual-4226-min0; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-d12-meter-standby-residual-4226-min0`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-d12-meter-standby-residual-4226-min0 names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-d12-meter-standby-residual-4226-min0 and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-d12-meter-standby-residual-4226-min0 and refs/heads/handoff-wip/r11-d12-meter-standby-residual-4226-min0-body.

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
PER-PR TASK
PR #4226 (R11-D12-METER-STANDBY-RESIDUAL; branch fix/r11-d12-meter-standby-residual), live head 83b46847f888701361375f281b0da48905aa514e. Review is blocked at that head: verdict/4226 9dfb3559, bus nonce f4d2a18d, round 2. The evidence is at probe/rev-4226-f4d2a18d, under ev/.

**The block.** It is unresolved since ea38194d.
- `draw_range.meter_on_kw` ends `min(standby, cfg_min) if cfg_min > 0.0 else standby`.
- config_flow accepts a configured minimum of 0 (`_number(0, 10, ...)`).
- So consider a gate-held flow-set-point install whose pump runs on its own. At minimum 0 it learns its idle at the running draw, and the threshold is uncapped above that draw: every run is dropped.
- The reviewer's probe (ev/probe_min0.py) reads:
  - at this head: `min=0.0 learned_idle=2.0 threshold=2.500 2.0kW-run-counted=False`;
  - control: `min=0.8 ... threshold=0.800 counted=True`;
  - base 12c3eaaad8: 0.100 at minimum 0, and the run counted.
- This is the regression your own body gives as the reason for rejecting alternative (b).

1. Merge origin/main into 83b46847 with the drivers installed (`python3 tests/env_drift.py --install-merge-driver`). Never touch VERSION or the claim files. Do not re-derive closures off Linux.

2. Write the failing test first: a `_MS_MATRIX` row that drives `fold` on the flow-set-point surface at minimum 0, with the idle at a running draw, and expects the run to count. Show it red at 83b46847.

3. Fix it with a bound that holds when no minimum is configured. For example: learn no raise without a configured minimum, or put a bound in the gate learner. Choose the architecturally sound one and say why in the body. Then re-run the reviewer's probe: min=0 must count the run, and the min=0.8 control must stay unchanged.

4. **D12.** Enumerate the axis the verdict names (minimum unset/set × gate-held flow set-point/other surfaces × pump running on its own/not). Every reachable row gets a named test, with a null control.

5. Mutation proof for each new check (mutant_run.py --spec, NULL surviving). Run the scoped prepr once (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 unless your delta reaches closures). Never raise a budget. tests/features.py is under the freeze manifest, so its growth must be net ≤ 0.

6. **Body.** Update `## Head`, `## Red checks` and the alternatives section. Answer the block point by point, citing verdict/4226 9dfb3559. Push handoff/r11-d12-meter-standby-residual-4226-min0 and handoff-body/r11-d12-meter-standby-residual-4226-min0, then stop.

The next review is the delta 83b46847..your head.
