Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the plan reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/plan-review.md; read it and CLAUDE.md. Call the owner tvofi. A new seat: you wrote no part of the plan.
Attack plan revision 4 on plan/r12 at 85eb16f2da364899954bedff7dea4be0d66e2c1d with its body. Inputs: the judge's ruling at 624787eac243edacc42925eb5214d5f9be4da691 (refs/heads/study/archscore/judge), decision 0018, the live roster. The plan was told: "The judge finds about 17.6 of 22.7 points in the merged and planned work, most of it from one arm (over the 40 % limit): say how the round closes that gap, or that it will not, with the reason. Moves that read 0 may be planned with a stated reason. Refactoring and de-duplication need no bug. Batches A to D in flight are fixed; weigh every added move against closure on 4 January, and give two versions if yours passes it." Check each of these.

## Owner's words, 24 December, 14:39 local (binding)

"Remember that the planner architect can plan refactorings and deduplications that are not related to bug fixes, the judge will have to take that into account."

What follows from it (the orchestrator's reading):
- The study tested the arms against later bug fixes only. That measures one benefit of better structure. It does not measure cheaper and safer changes, less code to read and test, or fewer places to keep in step. "Does not predict fixes" is therefore not "worth nothing", and is no reason by itself to drop an arm, lower its weight, or make it gate-only.
- The score must keep paying for a sound refactoring or deduplication that no bug asks for. Test each option against the planned moves (R12-MOVE-*, all seven parts of M3 among them): a table or counter change under which a sound one reads NULL or REGRESSES needs a stated reason, or is refused.
- It must still not pay for gaming: a move that only renames, respells or shifts code earns nothing.
- Say for each arm which benefit it stands for (fewer defects, cheaper change, less duplicated knowledge), and which of these has evidence, which is a judgement, and which nobody measured.
- The planner may plan such work on its own merit, with the reason and the expected effect on the score and on later work. It is not limited to findings or open issues, and it weighs it against the round's closing time.

Publish verdict.md (first line `Plan review: approve 85eb16f2da364899954bedff7dea4be0d66e2c1d` or `Plan review: revise 85eb16f2da364899954bedff7dea4be0d66e2c1d`) on refs/heads/plan-verdict/r12-rev4. Post DONE and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `planreview-archscore-rev4`