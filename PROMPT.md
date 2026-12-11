CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-outside-hybrid-source-p3, at head 9fcab2c0e8157314b64b189c7b084859d300a86b. Never send push notifications. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-outside-hybrid-source-p3
Fetch 9fcab2c0e8157314b64b189c7b084859d300a86b for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-outside-hybrid-source-p3 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-outside-hybrid-source-p3, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-outside-hybrid-source-p3, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-outside-hybrid-source-p3, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3 <body.md>`, which pushes refs/heads/handoff-body/r11-outside-hybrid-source-p3; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-outside-hybrid-source-p3`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-outside-hybrid-source-p3 names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-outside-hybrid-source-p3 and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-outside-hybrid-source-p3 and refs/heads/handoff-wip/r11-outside-hybrid-source-p3-body.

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
GROUP TASK: R11-OUTSIDE-HYBRID-SOURCE-P3 (outside #4001, critical path; no PR yet)
Read the group's row on handoff/audit-r11-roster, dev/programme/rosters/wave-r11-groups.json: its brief, files and 13 carries moved from R11-OUTSIDE-HYBRID-SOURCE-P2.
Design: design/r11-outside-hybrid-source-p2 at 558aa60aa6f83abe4ad1a6d2eea40d9b6070f65e (design.md), section 6 for part 3. Sections 4 and 5 give the D12 rows and the map-on fixture that the moved carries owe.
Context: #4202 (merged 9fcab2c0) shipped parts 2 and E only. SolveInputs already carries the source fields, and the optimizer prices a source when one is passed. No production caller builds that source today. Part 3 adds it:
- the coordinator and options reads that build the priced source for a solve (cost and availability);
- the boiler on/off setting and the manual-control switch (switch.py), as the reporter asked on #4001;
- the freeze rows in learning_freeze.py and the store fields in store.py;
- the tests/seam_map.json row.
Section-6 decisions were taken under mandate 6893738184 at 2026-12-09T11:15:25Z and are pending owner confirmation. Build them as decided, and keep them reversible. The body names them under that heading.
Also build or answer every moved carry. Re-measure each at your merge base first. Carries 0 and 1 are partly built: carry 0 item (1) and carry 1 row 15. The terminal-cap routing finding (verdict a53e831a finding 1) must be closed before the source ships, because this part makes the source reachable from production.
Rules:
- Failing test first. Mutation proof per fixer.md.
- Add a D12 combination matrix with a null control: every new row passes with the mode off on main.
- Every new string goes into every shipped language (en, sv, de, fi, nb, da).
- Never raise a budget. Claim files change only through the driver.
- Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` unless closures move).
- If the diff passes about 400 lines, stop and write BLOCKED.md with a split proposal. Never ship half silently.
Return: push handoff/<your topic> and handoff-body/<your topic>, with body sections per .github/PULL_REQUEST_TEMPLATE.md, then stop. R11-OUTSIDE-HYBRID-SOURCE-P4 waits on this merge.
