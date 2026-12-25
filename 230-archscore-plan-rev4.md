Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a seat of tvofi/heatpump_optimizer, model opus. Read CLAUDE.md first. Call the owner tvofi. Role: dev/governance/roles/architect-planner.md.
INPUTS BY SHA: the judge's ruling at c79a2ad7566e8190e8104a4f59099d674edc90fe on refs/heads/study/archscore/judge (README.md, sections "The planned moves" and "The target", and BUILD-ORDER.md); today's open issues (list them when you start and record the time); the live roster at 24f6fe78928e2b4b1d61e7c76b18aa1d21cf217a on refs/heads/handoff/audit-r12-roster; decision 0018 on main 4230235afbe0edc4e69dd97d00a50e8d09b10683.
Also: batches A to D (refs/heads/handoff/r12-batch-a, -b, -c, handoff-wip/r12-batch-c-next); the unbuilt findings D10-s1-01, D10-s1-02, D12-s2-02.

Added by the coordinator, 2026-12-24 (binding):
"The judge finds about 17.6 of 22.7 points in the merged and planned work, most of it from one arm (over the 40 % limit): say how the round closes that gap, or that it will not, with the reason. Moves that read 0 may be planned with a stated reason. Refactoring and de-duplication need no bug. Batches A to D in flight are fixed; weigh every added move against closure on 4 January, and give two versions if yours passes it."


## Owner's words, 24 December, 14:39 local (binding)

"Remember that the planner architect can plan refactorings and deduplications that are not related to bug fixes, the judge will have to take that into account."

What follows from it (the orchestrator's reading):
- The study tested the arms against later bug fixes only. That measures one benefit of better structure. It does not measure cheaper and safer changes, less code to read and test, or fewer places to keep in step. "Does not predict fixes" is therefore not "worth nothing", and is no reason by itself to drop an arm, lower its weight, or make it gate-only.
- The score must keep paying for a sound refactoring or deduplication that no bug asks for. Test each option against the planned moves (R12-MOVE-*, all seven parts of M3 among them): a table or counter change under which a sound one reads NULL or REGRESSES needs a stated reason, or is refused.
- It must still not pay for gaming: a move that only renames, respells or shifts code earns nothing.
- Say for each arm which benefit it stands for (fewer defects, cheaper change, less duplicated knowledge), and which of these has evidence, which is a judgement, and which nobody measured.
- The planner may plan such work on its own merit, with the reason and the expected effect on the score and on later work. It is not limited to findings or open issues, and it weighs it against the round's closing time.


Publish to plan/r12 as revision 4 with its body, then post DONE with the head40 and end. The owner's brief follows whole.

# R12-OWNER-PLAN-REV4 (owner order, tvofi, 2026-12-24)

The owner's words: "as the study is completed, I want the architect-planner make a new plan revision based on the issues open at the time, the new score and the objective function, including any new architecture improvements needed to converge fast."

Role: dev/governance/roles/architect-planner.md, opus. Starts the turn the judge of R12-OWNER-ARCHSCORE-STUDY has ruled. Base: plan revision 3 (db1021c4) with every deviation recorded since on plan/r12. Afterwards plan-review.md, by a new seat; only "Plan review: approve" sends it to the owner.

## Inputs, read at the start and named with their sha
1. Every open issue on GitHub, every open carry, every register item not closed, every group not done, every open pull request and handoff. Each gets a place or a reason; none is left unnamed.
2. The judge's table: which arms weigh what, which are undecided, which moves it ranks highest, the reachable dS.
3. Decision 0018: distance per dimension, and the terms generality, operation, regret, escapes, injected, refix, lead time.
4. What this round has taught: which files most fixes met in, which groups were re-cut or reviewed more than twice, which defects were caused by a fix of this round, where the coordinator slots waited.
5. The solve pipeline's design table (design/r12-move-m2-solve-pipeline, "Structure and score"): two figures of the old target were not reachable; the one further move large enough is the learners' step out of the coordinator (35 methods, 1,388 lines, 418 statements, counted, not prototyped).

## Output
- For each open fault: the module that should own the rule, and whether a move removes the cause for several faults at once. A class of faults gets the move, not a row of patches.
- New architecture improvements, each with: the faults it removes or prevents (by id), its reading in the new score from a prototype or a counted bound, size, edges, coordinator slots, what it delays, the measurement that stops it. None is included for its score alone.
- What is dropped, merged or moved, and why. Work under way is not re-cut without a named gain larger than what it loses.
- The order of waves and the critical path, from tools/plan/replan.py, at three times: as today, with the proposal, and with the proposal at half the assumed speed. Closure now 2027-01-02, target 2027-01-04T05:19Z. If the proposal passes the target, give two versions: the one that holds it, and the one that does not with what the extra days buy.
- Round 12's remaining dS target by the new score, reachable by named moves.
- Which running and queued seats must be told something, with the text for each.

## Limits
- Production behaviour first: faults a user can meet go before structure, unless the move is what cures them.
- No feature is removed. No budget raise is assumed.
- Execution goes on by revision 3 until revision 4 is approved; nobody waits for it, except a group the planner names as about to be thrown away.
- An id without a published section stays an open carry: name it as unbuilt, nothing more.

## Owner's words, 24 December, 14:39 local (binding)

"Remember that the planner architect can plan refactorings and deduplications that are not related to bug fixes, the judge will have to take that into account."

What follows from it (the orchestrator's reading):
- The study tested the arms against later bug fixes only. That measures one benefit of better structure. It does not measure cheaper and safer changes, less code to read and test, or fewer places to keep in step. "Does not predict fixes" is therefore not "worth nothing", and is no reason by itself to drop an arm, lower its weight, or make it gate-only.
- The score must keep paying for a sound refactoring or deduplication that no bug asks for. Test each option against the planned moves (R12-MOVE-*, all seven parts of M3 among them): a table or counter change under which a sound one reads NULL or REGRESSES needs a stated reason, or is refused.
- It must still not pay for gaming: a move that only renames, respells or shifts code earns nothing.
- Say for each arm which benefit it stands for (fewer defects, cheaper change, less duplicated knowledge), and which of these has evidence, which is a judgement, and which nobody measured.
- The planner may plan such work on its own merit, with the reason and the expected effect on the score and on later work. It is not limited to findings or open issues, and it weighs it against the round's closing time.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `archscore-plan-rev4`