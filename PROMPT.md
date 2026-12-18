CLOUD FIXER seat for PR #4344 of tvofi/heatpump_optimizer, at head 0aceafdc4f6f5166545b32c6cca1dbd83f68b9e2. Never send push notifications. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-round-end-triage-4344-r2
Fetch 0aceafdc4f6f5166545b32c6cca1dbd83f68b9e2 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-round-end-triage-4344-r2 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-round-end-triage-4344-r2, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-round-end-triage-4344-r2, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-round-end-triage-4344-r2, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-round-end-triage-4344-r2 <body.md>`, which pushes refs/heads/handoff-body/r11-round-end-triage-4344-r2; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-round-end-triage-4344-r2`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-round-end-triage-4344-r2 names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-round-end-triage-4344-r2 and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-round-end-triage-4344-r2 and refs/heads/handoff-wip/r11-round-end-triage-4344-r2-body.

Brief (snapshotted when this payload was rendered):
STANDING TERMS (identical for every repair seat of this batch; the per-PR task follows the line PER-PR TASK).
- Contract: dev/governance/roles/fixer.md and CLAUDE.md at origin/main bind you; read both first. Mandate 7761231887 (scope all) is in force.
- Identity: git user.name tvofi, user.email 70032254+tvofi@users.noreply.github.com. You push refs only (handoff/<topic>, handoff-wip/<topic>, handoff-body/<topic> via tools/audit/seat/handoff_push.sh / body_push.sh / bus.sh); never open, edit, close or merge a pull request, never post a comment, never touch the merge train, a ruleset or an approval.
- Start from the exact commit the PER-PR TASK names; fetch it and work on top of it.
- Budgets: never loosen a *_budgets.json cap quietly. If only a raise is sound, record the payments tried and the archscore dS in the body's `## Raise justification` (CLAUDE.md rule 2, mandate scope all).
- Golden fixtures are claimed, not re-recorded (CLAUDE.md rule 3). Never touch VERSION, the manifest version or RELEASE_NOTES headings.
- If tests/closures.json moves, re-derive with ./tests/derive_closures.sh --single <script> only; never a full derive. A predicted INERT READS red: `python3 tools/pr/ci_predict.py --apply-inert`.
- Reds: only a red named by `python3 tools/audit/seat/merge_train.py owed-reds` is owed an answer; `tests / nightly-status` never is. Read each owed red yourself (`bash tools/audit/seat/failure_logs.sh <pr>`); the lines quoted in the task are the dispatcher's read at the stalled PR head and may be stale at yours. For each, establish whether the PR causes it (compare against main at the merge base) and fix what the PR causes; name any that are main's in `## Red checks`.
- Proof: scoped prepr (`PREPR_SKIP_CLOSURES=1`, GATE_SCOPE=auto) is enough; CI is the authority. Every quantified claim carries a null control (fixer.md step 3): the command, and the result that would have appeared had it been false.
- Body: start from the live PR body (`gh pr view <pr> --json body`), add a `## Head` note listing each repair, name every owed red under `## Red checks`, every unpinned site under `## Unpinned sites`, every finding item with a valid `Carry:`; push it with body_push.sh under the same topic as the code.
- Comms: heartbeat a handoff-wip/<topic> push at least every 45 min while working; if re-fired, resume from the refs a previous seat left under your topic.
- Before handoff (coordinator, 2026-12-09 20:45Z): run `python3 tests/mutation_table.py --pin-killed --base origin/main` and the 40-word sentence check (tests/doc_claims.py's comment ratchet), and commit what they pin or shorten.
- Hand off at your first clean scoped `tools/pr/prepr.sh` head: push handoff/<topic> + handoff-body/<topic>, then stop. Do not push to the PR branch; the relay updates the PR as the App (update_pr.sh with HANDOFF_TOPIC=<topic>), and a delta reviewer follows. Report the handoff sha, the files changed and the checks you ran in your final message.

PER-PR TASK
PR #4344 (R11-ROUNDEND-PROPOSAL-TRIAGE, round-end proposal triage, first pass P801 to P816). Head 0aceafdc4f6f5166545b32c6cca1dbd83f68b9e2. Start from that exact head. Edit only `dev/programme/triage/r11-roundend.md`, this PR's delivery row and the body. Build no proposal: an ACCEPT is built at round 12's start (dev/governance/roles/proposal-triage.md).

Task 1: the delta pass. Append a section `## Delta pass (2026-12-18)` to `dev/programme/triage/r11-roundend.md`, numbered on from P816. It rules each of the 18 inputs below under proposal-triage.md and the same bars the first pass states (kill criterion, machinery target, card L5 per instrument). Re-measure every bar at origin/main as you start; main is at or past 860a9d61. Each verdict cites what it rests on (a main commit, a ruling in dev/programme/RULINGS.md, or the group's roster text). Write no private path and no username, as in the first pass.

A. The 13 roster groups at `resume.stage: deferred`, each deferred to "the round-end instrument triage". Read each one's brief, carry and resume.note on `handoff/audit-r11-roster` at 8d28d48e181142bd511939cdee30ea0c1bd49591, in dev/programme/rosters/wave-r11-groups.json:
 1. R11-GH-READ-PRCONTRACT-WIRE: the remaining git-transport classifier half (14 merge_train seams plus app_approve); half 1 merged as #4021 (82fac11706).
 2. R11-CARRY-TOOLCHAIN-HELD: 3 carries, each waiting on a decision (ruling 2026-11-17).
 3. R11-BEAT-RESIDUE-P2. Groups 3 to 12 were cut 2026-12-09 by the carry dismissal audit.
 4. R11-ROUND-METRICS-RECORDS
 5. R11-POLICY-FRICTION-VOCABULARY: rule it against #4345 (R11-FRICTION-VOCABULARY, merged 2026-12-18 as 860a9d61, "one Friction vocabulary (#3766)"). If #4345 answers it, the verdict is REJECT-answered, citing 860a9d61.
 6. R11-CARRY-PREDICT-P3
 7. R11-DISPATCH-STOP-TEXT-P2
 8. R11-INSTR-RESIDUE-P2
 9. R11-REPO-LISTING-GROWTH
 10. R11-RATCHET-NEW-ROW-OWN-PR
 11. R11-GOV-CRON-FRICTION-REPAIRS
 12. R11-ORCH-LIVE-CHECKS
 13. R11-MUTATION-INSTRUMENT-FIDELITY: cut 2026-12-10 for R11-MUTATION-SURVIVOR-ROUTING.

B. Proposals filed after the first pass's cut (9c8b3a9c33, 07:53Z). The orchestrator pushes the anonymised texts of 14 and 15 to `dispatch/r11-roundend-proposals` before this seat fires; read them there.
 14. P-R11-PRUNE-LIVE-REF-FILTER (10:13Z): prune_refs.py would archive-delete live seat refs mid-round (4512 of 4530 refs in a dry run); it needs a live-ref filter.
 15. P-R11-STRESS-SWEEP-MARGIN (10:34Z): tests/stress.py's host-relative budget (68.54x) failed a ciproxy at 71.98x, while an interleaved A/B measured NOISE (solver CPU B/A 1.003).
 16. mint_loop.sh should refuse a short `--reviewed-head` at start, not on every attempt (2026-12-18 10:18Z).
 17. The mint loop ends silently on a review_packet REFUSE; it should raise a board line (#4332 sat unminted 06:21Z to 10:22Z).
 18. A green required `gate` at a head does not mint the reviewer while a ciproxy at that head reads FAIL on a host-relative budget (#4301 at 05c53c4a: gate success 09:13Z, ciproxy FAIL 09:23Z on stress.py only).

The roster stage each verdict owes. This is binding: `closeout.py --apply` lists every group not at done or absorbed, less the `RULED_STAGES` (refused, refuted) in tools/audit/seat/roster_lib.py:579, as a blocker. A group left at `deferred` keeps round 11 from closing.
- For each of groups 1 to 13, state its stage edit as one line under its verdict:
  - `Roster: R11-<G> -> refused` for REJECT or LOG;
  - `Roster: R11-<G> -> absorbed --into <live group>` for MERGE-INTO a live group;
  - `Roster: R11-<G> -> done` only where main already holds the change, citing the sha.
  - ACCEPT (built at round 12's start) must still leave round 11. Write `Roster: R11-<G> -> refused` with the reason "accepted for round 12 by <P-id>", and add the group to this file's round-12 build list. RULED_STAGES has no other closed stage for deferred work.
- For R11-CARRY-TOOLCHAIN-HELD, also give each of its 3 carries a mark (`implemented <sha>` | `moved <GROUP>` | `dismissed <reason>`).
- You may not write the roster. End the section with a fenced block `ROSTER-EDITS`, one `tools/audit/seat/roster_edit.py` command per line (`set-stage <group> refused|done`, `set-stage <group> absorbed --into <host>`, `mark-carry <group> --match <text> <kind> <value>`). The orchestrator applies them at this PR's merge.
- Items 14 to 18 are proposals, not groups. They take a verdict and no roster edit.
- End with the line `proposals filed after 2026-12-18T<HH:MM>Z: none`, the time this pass read its inputs.

Task 2: the body. Start from the live PR body (`gh pr view 4344 --json body`).
- Add a `## Head` note for the delta pass.
- Add under `## Red checks`, re-read at your head (`python3 tools/audit/seat/merge_train.py owed-reds`; `bash tools/audit/seat/failure_logs.sh 4344`):
  - `gate`: the roll-up of the two reds below; nothing else is owed.
  - `governance / policy-docs`: the machinery target, not a defect of this diff. Measured at the plan audit, `python3 tools/audit/machinery_ratchet.py --check --base 860a9d61df78701ebde772114c5f5c7422fe9d86 --head 0aceafdc4f6f5166545b32c6cca1dbd83f68b9e2 --pr 4344` prints `FAIL target nonproduction_merges 412 <= 406 + band 5`. The control is the same command at base 7bf6b58b01, before #4345 merged, which printed `ok target nonproduction_merges 411 <= 406 + band 5`. Re-run it at your base and quote both lines. The candidate passes once production merges drop the window's oldest production rows (the 2nd and 3rd oldest at 7bf6b58b). Answer: pay by production merges (ratchet-budgets.md, the machinery section). There is no cheaper detector: the ratchet is the detector.
  - `pr-contract / pr-contract`: red at 0aceafdc on this body's missing `## Red checks` line. This edit answers it. Run `node tools/policy/policy_lint.mjs --pr-body <body>` until it prints 0 errors.
  - `tests / nightly-status`: non-required; owes nothing.
- Friction lines must name a policy file (#4345's rule: `<policy file>: <kind>: <evidence>`).
- Push the code to handoff/<topic> and the body with body_push.sh under the same topic.

Proof: `node tools/policy/policy_lint.mjs --pr-body <body>` prints 0 errors; `node tools/policy/brief_lint.mjs` passes on the triage file if it reads it; the scoped prepr (`PREPR_SKIP_CLOSURES=1`) is clean. Quote each command's last line in your final message.
tvofi dispatch: dispatch/fixer-r11-round-end-triage-4344-r2
