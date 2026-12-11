CLOUD FIXER seat for PR #4183 of tvofi/heatpump_optimizer, at head 7544061ff488bdf568a1498ed7c3c1116c703e47. Never send push notifications. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-nightly-slow-lane-4183-coldrank-p2
Fetch 7544061ff488bdf568a1498ed7c3c1116c703e47 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-nightly-slow-lane-4183-coldrank-p2, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-nightly-slow-lane-4183-coldrank-p2, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-nightly-slow-lane-4183-coldrank-p2 <body.md>`, which pushes refs/heads/handoff-body/r11-nightly-slow-lane-4183-coldrank-p2; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-nightly-slow-lane-4183-coldrank-p2 names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2 and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2 and refs/heads/handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2-body.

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
PR #4183 (R11-NIGHTLY-COLD-RANK's host PR; branch fix/r11-nightly-slow-lane), live head 7544061ff488bdf568a1498ed7c3c1116c703e47. Review is blocked at that head (verdict/4183 0abf9a250a, nonce 32fd139c): the cold all-off ranking in HeatPumpOptimizer._solve_space ships an undescended plan that the DHW planner prices the coil from, while the warm re-solve publishes another plan.

The design is now approved: design-verdict/r11-nightly-cold-rank 6824f4d925 approves design/r11-nightly-cold-rank at 5c457b7024af413bc38e100f41021cb09f72e78a (design.md, revision 6). Build exactly that shape and nothing else.

Resume the predecessor's work. It is at handoff/r11-nightly-slow-lane-4183-coldrank 45822d096a (hpo-fixer), and its body is at handoff-body/r11-nightly-slow-lane-4183-coldrank. design.md's section "What the fixer keeps from 45822d096a, and what changes" says which commits stay and which change. Start from 45822d096a, not from 7544061f.

1. Merge origin/main into your branch with the drivers installed (`python3 tests/env_drift.py --install-merge-driver`). Never touch VERSION. Never re-record either claim file. Never run a full derive_closures.sh off Linux.

2. Implement design.md's Shape:
   - W(S, D) is one helper that applies `_realize_joint` and then `_shipped_and_received`.
   - The all-off arm prices its hot water at its own walk through a self-pricing loop that converges at W.
   - When the loop does not converge, the arm is withdrawn.
   - No zero-power build (optimizer.py :5909, :492) and no unadopted entry may be the published object on this arm.
   - `arm_through` makes no second joint call.

3. Evidence follows design.md's "Evidence, by file" and the D12 matrix. Each row gets a named test, run on all four kernels (`cloud-setup.sh --kernels`).
   - T5 carries a non-vacuity precondition, max |D~ - D| > 1e-3, and a mutation that forecasts at (S_k, D_k).
   - T6 runs with the bottom probe present and absent. It is byte-identical to 45822d096a, and its control is a mutation of the predicate.
   - The original block must be answered:
     (a) The priced coil temperatures and the credited power equal the published plan's within 0.05 K on every kernel. This holds naturally, and also under the reviewer's forced predicate (`... - 1e-9 or True`).
     (b) The replay cycle_cost of owner-2026-10-30-away.json stays under its COST_BUDGETS budget over two draws. There is no budget raise.

4. Carries from the approving verdict, which you must do:
   - wood-mean-cite: `wood_mean_temperature` is at external_heat.py:47-63, not 79-94. Cite the right lines in the tests and in the body.
   - two-tank-fallback: at the merged base, confirm that coordinator.py's two-tank reader falls back to the single-tank abstraction when the wood mean is None. Do this before T6's byte-identical assertion is treated as the null control, and cite the file:line.
   - The design's carries coil-goldens, outer-plan-fields and withdrawal-rate are yours. For withdrawal-rate, put the withdrawn-cycle count with its enumerator in `## Figures`.
   - zero-power-builds and clamped-noncoil-pricing belong to the `_co_optimize` seam. They are not yours, so leave them as carries.

5. combi-off-ship is an orchestrator ruling that gates merge, not your build. State it in the body with the room-min control (predicted_cost 6.00 vs main's 7.75 at 0 °C), and report any non-zero withdrawal count under it.

6. Mutation proof for each new check: mutant_run.py --spec, with NULL surviving. Run the scoped prepr once (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 unless your delta reaches closures). The structural ratchet only moves down. If a metric would grow, pay it in code. Never raise a budget.

7. Body: update `## Head`, `## Red checks` and `## Figures`, citing verdict/4183 0abf9a25 at 7544061f and design-verdict 6824f4d9. Push handoff/r11-nightly-slow-lane-4183-coldrank-p2 and handoff-body/r11-nightly-slow-lane-4183-coldrank-p2, then stop.

The next review is the delta 7544061f..your head. It confirms the block is resolved and the design is followed.
