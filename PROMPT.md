CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-outside-hybrid-source-p3a, at head e6591256e96d350973bd435bed1cd99465754a54. Never send push notifications. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-outside-hybrid-source-p3a
Fetch e6591256e96d350973bd435bed1cd99465754a54 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-outside-hybrid-source-p3a before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-outside-hybrid-source-p3a, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-outside-hybrid-source-p3a, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-outside-hybrid-source-p3a, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3a <body.md>`, which pushes refs/heads/handoff-body/r11-outside-hybrid-source-p3a; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-outside-hybrid-source-p3a`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-outside-hybrid-source-p3a names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-outside-hybrid-source-p3a and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-outside-hybrid-source-p3a and refs/heads/handoff-wip/r11-outside-hybrid-source-p3a-body.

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
FIXER TASK, no PR yet. Group R11-OUTSIDE-HYBRID-SOURCE-P3, building part 3a of outside #4001 (Markus8510). Critical path, outside.

Your predecessor stopped with a split proposal at handoff-wip/r11-outside-hybrid-source-p3 aa5ed1231a (BLOCKED.md). Dispatch adopted that split on 2026-12-11 under mandate 6893738184. This group now builds **P3a only**:
- **P3B** (reachable: options, D7 refusals, entity reads, interval replay, docs) is a separate group after this one.
- **P3C** (surface) follows P3B.

Read the BLOCKED.md first; its measurements stand.

P3a covers state and freeze. It is inert in production, about 300-350 lines:
- `hybrid_source.py`: HybridFlags; persist and restore through `store.save_held`/`load_mapping`; availability resolution (flag AND entity, unknown/stale, the cooling reason).
- The `store.DOMAINS` entry.
- `coordinator.async_set_hybrid_source` with its restore (seam_map `core`).
- The two switches, gated on a configured mode.
- The three `_ADDITIVE` rows in learning_freeze.py, with their `Facts` fields filled from the flags and availability (manual, unknown, stale).
- Design 558aa60aa6 section 6 decisions (1) and (2), built as decided and named pending owner confirmation.
- The switch strings in all six shipped languages (en sv de fi nb da).

Nothing is reachable until P3B offers the option, so the tests drive P3a by constructed config. Your carries are 3, 4, 9 and 10. Carries 0, 1, 2, 6, 7, 8, 5, 11 and 12 moved to P3B and P3C; leave them.

Rules:
1. Base: origin/main. Write the failing test first.
2. The D12 matrix has a null control: with the mode unconfigured, the base output is byte-identical.
3. Mutation proof for each new check (mutant_run.py --spec, NULL surviving). Run the scoped prepr once (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 unless your delta reaches closures).
4. Never touch VERSION or the claim files. Never raise a budget. Classify every new tracked file (a closure or INERT).
5. If the diff still passes about 400 lines, stop again with BLOCKED.md.
6. Push handoff/r11-outside-hybrid-source-p3a and handoff-body/r11-outside-hybrid-source-p3a. The body names the group R11-OUTSIDE-HYBRID-SOURCE-P3 and the PR title "R11-OUTSIDE-HYBRID-SOURCE-P3: hybrid source state, switches and freeze rows (part 3a of #4001)". Thank @Markus8510 in the body. Then stop.
