CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-carry-loop-policy-p2, at head 5b5d86ff383a44e8cb40b7a95c56aad619d40c66. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=R11-CARRY-LOOP-POLICY role=fixer dimension=- model=opus seat=fixer-r11-carry-loop-policy-p2
Setup: `git fetch --unshallow --tags origin`. Before any commit, pin the seat identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render fixer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your own cut from origin/main. Fetch 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-carry-loop-policy-p2 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-carry-loop-policy-p2, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). If you must stop on a question, first push `BLOCKED.md` with a `Question:` line to refs/heads/handoff-wip/r11-carry-loop-policy-p2, even with no code. Then push the code to refs/heads/handoff/r11-carry-loop-policy-p2, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-carry-loop-policy-p2 <body.md>`, which pushes refs/heads/handoff-body/r11-carry-loop-policy-p2; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-carry-loop-policy-p2`. When body_push.sh exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-carry-loop-policy-p2 and stop; the relay folds the carries and re-runs body_push.sh. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
A red is owed a `## Red checks` answer, and may block, only when its name is in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (defect-root-cause.md); any other red is neither answered nor a block.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-carry-loop-policy-p2 and refs/heads/handoff-wip/r11-carry-loop-policy-p2-body. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
The loop-study countermeasure cards L2, L4, L5, L7 and L8 into policy: countermeasure order (delete, self-repair, narrow, new refusal last), induced follow-up work priced in the cost test, triage by instrument with a third accepted change owing a redesign, a kill criterion for loops on k or hotfix share, and machinery-friction RCA by family at round end; in dev/governance/roles/root-cause.md, proposal-triage.md and dev/governance/rules/defect-root-cause.md. Policy: merges on the owner's approving review or under a mandate in force. Null control: replay the loop-study's cases through the new text; each card must change at least one recorded disposition or it is dismissed. Done when each card is in its policy file or refused. Sources: R11-PRE-MACHINERY-LIMITER (PR #3627). Every carry below is copied verbatim from its source group; re-measure each carried figure at your own merge base before building, and dismiss with the number any carry that no longer reproduces there. Created by the round-11 carry map (handoff-wip/r11-carry-map, the round-11 carry map).

After: none

Carry 0: Loop-study card L2 (owner: yes; card O2: its policy text is approved under the mandate if sound), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P742 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

**L2. Order of countermeasures: delete, then self-repair, then narrow, and a new refusal last.**
- **Change:** `root-cause.md` section 5 and `proposal-triage.md` require a countermeasure to state why each earlier rung is not possible before proposing a later one. A new refusal prints its own repair command. It also shows its refusal count on the last 20 healthy heads (a shadow run) before it gates anything.
- **Evidence:** 48 of 76 analyses add or widen a detector and 21 heal, delete or narrow. 45 of 51 machinery hotfixes are repeats, most of them over-refusals. Refusal words tripled.
- **Effect on k:** lowers D x p, the use-driven inflow, and h for new checks.
- **Cost:** two policy paragraphs; a shadow run per new refusal.
- **Risk:** a real defect class left undetected. Mitigation: product checks are exempt from the ordering.
- **Replaces:** nothing. **Touches:** `mechanise-before-policy` (10-24) stays, read as repair before refuse.

Carry 1: Loop-study card L4 (owner: yes; card O2: its policy text is approved under the mandate if sound), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P742 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

**L4. Price induced work in the cost test.**
- **Change:** `defect-root-cause.md` and `proposal-triage.md` add two terms to the cost side. One is expected follow-up items: the instrument's own measured offspring rate from L1, times the mean cost of an item. The other is the number of generated artifacts or pins the change stales in open branches. Until L1 has a round of data, use this round's figures: 2.9 follow-up items per RCA and 0.22 hotfixes per machinery merge.
- **Evidence:** 67 of 76 analyses carry a numeric cost test and 51 of 76 are repeats; none priced its follow-ups.
- **Effect on k:** lowers a for changes to instruments that breed.
- **Cost:** two sentences and one lookup.
- **Risk:** a needed fix priced out. Mitigation: the existing exceptions (red required check on main, production defect, owner order).
- **Replaces:** the "standing seconds only" reading. **Touches:** sharpens the 20% bar; does not change it.

Carry 2: Loop-study card L5 (owner: yes; card O2: its policy text is approved under the mandate if sound), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P742 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

**L5. Triage by instrument, not by proposal; the third accepted change to one instrument in a round owes a redesign decision.**
- **Change:** at the round-end consolidation the triage seat groups proposals by the instrument they name and rules once per instrument: retire it, simplify it, redesign it (a designer note), or leave it. A fourth patch is not an option.
- **Evidence:** `merge_train.py` took 58 accepted proposals. 169 accepted proposals hit an instrument with ten or more earlier accepts. The gate-deferral analysis is titled "the producer of a deferral was fixed three times, its reader never".
- **Effect on k:** replaces many small changes, each with offspring 0.3 to 0.5, by one designed change.
- **Cost:** a designer seat for perhaps six instruments at round end.
- **Risk:** a redesign larger than the patches; #3315 was one such. Mitigation: L6's reversal, and promotion one change at a time.
- **Replaces:** per-proposal rulings for instruments past the threshold. **Touches:** gives the 11-13 freeze shape its unit of consolidation.

Carry 3: Loop-study card L7 (owner: yes; card O2: its policy text is approved under the mandate if sound), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P742 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

**L7. A kill criterion for the loops.**
- **Change:** two thresholds read from the L1 enumerator each week: k at or above 0.8, or machinery-own hotfixes above 15% of code merges. When either holds for two consecutive weeks, RCA seats record cause and state only and build nothing, and proposals are logged only, until the next round start. The owner sets the numbers.
- **Evidence:** k was 0.76, 0.74, 0.71 and 0.95 in w2 to w5, and the hotfix share 20% then 30%, with no rule responding until the owner's ruling on day 30.
- **Effect on k:** a ceiling.
- **Cost:** two lines in the round playbook.
- **Risk:** a real barrier delayed by a round. Mitigation: product defects and barriers for product classes are exempt.
- **Replaces:** nothing; it is the backstop once the freeze lifts. **Touches:** `audit-class-barrier`, for machinery classes only.

Carry 4: Loop-study card L8 (owner: yes; card O2: its policy text is approved under the mandate if sound), routed here by the round-10 round-end triage (triage: dev/programme/triage/r10-round-end.md#P742 at 2e17928032; ratified by tvofi 2026-11-15). Re-measure every figure at this group's own base. Source text, verbatim:

**L8. Root-cause analysis of machinery friction by family at round end; per defect only for the product and for outages.**
- **Change:** a product defect, a release defect or an outage keeps its own RCA seat at once. Repeated machinery friction is counted during the round (family and occurrences, by L1) and analysed once per family at round end, feeding L5.
- **Evidence:** 67 of 76 analyses were about machinery and 42 were triggered by recurring friction. Each produced 2.9 follow-up items. The friction family alone has at least seven analyses.
- **Effect on k:** removes the largest generator of follow-up items and gives the analysis the whole family at once.
- **Cost:** negative; fewer seats.
- **Risk:** a machinery cause forgotten by round end. Mitigation: the count is mechanical and the family list is the triage input.
- **Replaces:** per-event RCA seats for machinery friction. **Touches:** the owner's "RCA dispatch immediately" ruling and the third-instance rule, for machinery only. This card reverses part of a standing ruling.

Carry 5: Moved from R11-INTAKE-R10-RESIDUE carry 64 (0-based at roster ae31cab3a2) by the round-11 architect, plan revision 7, on the owner's ruling of 2026-12-02 that nothing is deferred to round 12 (the orchestrator's un-deferral under mandate 6893738184). Text verbatim:

From r10-closeout-prep-p2, body item 68d05f47: carry-201 entry 16 (file removed): the round-10 root-cause seat for R10-RCA-ORCH-CONTINUITY (class N-silent-stop, #2557), whose countermeasure is the detector tools/audit/seat/pulse.py and whose record is dev/audit/rca/R10-RCA-ORCH-CONTINUITY.md -- Owner's call, not a seat's: choose the barrier the record's section 6 names -- (A, recommended) an hourly scheduled cloud probe at origin/main running `pulse.py --dump` that notifies the owner on exit 1 or 2, account configuration with no tree change; or (B) an hourly CI cron running `pulse.py`, which puts pulse.py and bus.sh on the required-check enforcement surface and whose failure mail reaches only the cron line's last editor. Until one runs, `dev/audit/config/bugclasses.json` records N-silent-stop as `detector`, never `barriered`, and no seat may record it otherwise on the strength of the self-test or sweep step 5. Carry: R11-INTAKE-R10-RESIDUE (items 68d05f47)

Carry 6: Moved from R11-INTAKE-R10-RESIDUE carry 71 (0-based at roster ae31cab3a2) by the round-11 architect, plan revision 7, on the owner's ruling of 2026-12-02 that nothing is deferred to round 12 (the orchestrator's un-deferral under mandate 6893738184). Text verbatim:

Issue 3369, the derived friction family `other (untaught) (family)`, over threshold in every window v7.1.8 to v7.1.13 (4-8 PRs). R10-RCA-OTHER-UNTAUGHT refused its singletons as noise; R10-RCA-FRICTION-OTHER-FAMILY-P2 section 1 left open whether `statsFamilies` should subtract declared-family members. Closing re-files it every tag. Decide the keying change, the vocabulary ruling, or a recorded refusal.

Carry 7: Moved from R11-INTAKE-R10-RESIDUE carry 154 (0-based at roster ae31cab3a2) by the round-11 architect, plan revision 7, on the owner's ruling of 2026-12-02 that nothing is deferred to round 12 (the orchestrator's un-deferral under mandate 6893738184). Text verbatim:

Moved from R11-OUTSIDE-HONEST-STARTS-RUNS carry 8 (0-based at roster 61c60707c1) before pull request 3602 merges, because the parent goes carries-open at that merge and takes no carry (round-11 orchestrator's routing, 2026-11-15). A process friction line of pull request 3602's body about design-review.md, for the round-11 architect's triage; its own instance was answered by owner ruling D2. Text verbatim:

From r11-outside-honest-starts-runs, body item 7e48b773: design-review.md: unclear: an owner decision routed in round 1 and "still open" at `approve` reaches the fixer with no ruling; the previous seat blocked on it and the re-fire did not answer it. Carry: R11-OUTSIDE-HONEST-STARTS-RUNS (items 7e48b773)

Carry 8: Moved from R11-INTAKE-R10-RESIDUE carry 155 (0-based at roster ae31cab3a2) by the round-11 architect, plan revision 7, on the owner's ruling of 2026-12-02 that nothing is deferred to round 12 (the orchestrator's un-deferral under mandate 6893738184). Text verbatim:

Moved from R11-OUTSIDE-HONEST-STARTS-RUNS carry 9 (0-based at roster 61c60707c1) before pull request 3602 merges, because the parent goes carries-open at that merge and takes no carry (round-11 orchestrator's routing, 2026-11-15). A process friction line of pull request 3602's body about finding-propagation.md, for the round-11 architect's triage. Text verbatim:

From r11-outside-honest-starts-runs, body item ab721197: finding-propagation.md: unclear: the note asks that R10-DUTY-SWITCH-PLANNER-PRICE's failing tests be reported, not rewritten, and the gate asks for a green script; this body restates eight of them with reasons. Carry: R11-OUTSIDE-HONEST-STARTS-RUNS (items ab721197)

Carry 9: Moved from R11-INTAKE-R10-RESIDUE carry 180 (0-based at roster ae31cab3a2) by the round-11 architect, plan revision 7, on the owner's ruling of 2026-12-02 that nothing is deferred to round 12 (the orchestrator's un-deferral under mandate 6893738184). Text verbatim:

From r11-outside-honest-starts-runs-p3-p2, body item 0ad646f0: finding-propagation.md: unclear: a dependency on a handed-off, unmerged predecessor (P2's mutants file) has no tree to land a carry in (roster carry 7, item be94cc35). It is a policy and instrument question for the round-end proposal triage, not this part. Carry: R11-INTAKE-R10-RESIDUE (items 0ad646f0)

Part 2 of 2: build carries 5-9; the others are later parts dispatched at this part's handoff; answer none of them
