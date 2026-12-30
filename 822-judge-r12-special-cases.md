Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because it weighs seven reports against the objective function and decides what leaves the product
Decision: which special cases of round 12 are removed, merged, kept or measured further, and in what order fixers take them

# Judge: the special cases round 12 added

You are the judge of R12-OWNER-SPECIAL-CASE-AUDIT. Read-only for the product. You wrote none of the seven parts.

Owner orders, 2026-12-25: "Audit any prior work landed in this round for special case handling complexity, such functions have to significantly improve some aspect and have a solid rationale against the objective function to be allowed." And: "be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension".

Read first: decision 0018, dev/governance/roles/judge.md, dev/governance/dimensions/D12.md and D7.md. Then all seven returns, table.tsv and SUMMARY.md, patches and tools where there are any:
audit/r12-special-cases-a1 at 47dd6768275d, -a3 at a128625b6343, -a4 at f2d6261c5289, -a5 at b9253054dc77, and the tips of -a2 (5bfafe10cfe3), -a6 (11ec408e461e), -a7 (c21b87c0123a). If a tip has moved, read the newer one and say so.
Scope: v11.0.0 8178ae9f to v11.1.0 638ef80f (a1 to a5); the waiting batches (a6: D1 and F; a7: batch D at 4a44a6f3).

## The bar
KEEP needs both a general reason (physics, a user setting, actuator or data safety, Home Assistant's contract, a measured budget) and a significant improvement: it prevents a wrong or unsafe actuation, lost data, missed hot water, a crash or a broken contract that can really occur, or moves cost, comfort or solve time on the rows it serves by more than twice the null and at least one percent. A test that goes red without the item is no reason. "A wrong figure or text shown to the user" is not named by the owner's bar: list those items apart, with their count, and do not remove them on that ground alone.

## Decide
1. Every REMOVE and MERGE row, and every KEEP that rests on argument only and costs more than ten lines or three branches. Confirm or overturn, with one line of reason each. A row's verdict is void if its harness does not move under its own control.
2. Re-measure, both arms on this box with the null beside, one job at a time: the five removals with the largest claimed effect, the five largest KEEPs argued from code only, and any row where two parts disagree. a1's M08 (headroom through the derate; winter_single_dhw 798.80 to 97.48) first: check hot-water windows and the lowest tank temperature, reported 2.19 K lower. Do not use a run a part already published at the same tree as your own.
3. Across the parts: one question answered in several places (the zone-group engine beside the one- and two-zone code in a2, a6 and a7; hot-water shortfall judged by two walks; "a charge runs"; the grid fee; stores' ceilings). For each name the one owner module and the one form that remains.
4. Zone groups: no product step writes them today; the setup flow (handoff/r12-fix-nzone-config-flow-r3) is reviewed and lands in this round. Judge these items as if it had landed. Say whether "one engine for every house" (a2 G5, a6 G5, a7 group 3) belongs in this round, given CPU 1.05 to 2.12 times, or in round 13, and what of it is safe now.
5. The combi store part of batch D is being rebuilt (design note approved 2026-12-25). Do not order removals there: list what the rebuild must have deleted or must justify, for its reviewer.
6. The process view in the card: a5's one table of named pipes, a2's 19 hand-drawn items. The owner sees pictures before and after before anything lands; keep it as its own group, last.

## Return
Ref audit/r12-special-cases-judge, name fixed, a stub pushed at the start: VERDICT.md, decisions.tsv (part, row, file, their verdict, yours, reason, evidence), logs.
VERDICT.md, plain English: counts per verdict before and after you; what the audit removes in lines, branches and functions; then the removal groups. Each group: at most one module family; one fixer; rows by part and id; the patch or what is missing of it; tests that must change and what a user loses (nothing, or named); the check that proves it; the batch it must wait for (main now, D1, F, D2, E); sonnet where the removal is spelled out line by line, opus where a rule is redesigned. Order the groups by benefit per risk, faults first. Name which groups can run side by side without touching the same file. State which could wait for round 13 at no loss, and why. Archscore is not required per item: it runs out of memory on some trees; count lines and branches, and score only if a run ends within 15 minutes.
Defects from "Also seen" are already carried; do not judge them.
Scan every pushed file for host paths. Push early and after each section. CLAIM.md governs progress lines and runs in the background.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `audit/r12-special-cases-judge`