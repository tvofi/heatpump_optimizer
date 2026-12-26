Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Delta plan review: round 12, D5/D6 placement and the plan cut

You are the plan reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/plan-review.md; read it and CLAUDE.md. Delta review only: `git fetch origin refs/heads/handoff/audit-r12-plan-d5d6-cut refs/heads/handoff/audit-r12-plan refs/heads/plan/r12`, review `git diff b0e6e198 cfa436c3` (b0e6e198 is the approved plan; e4be6130 and the cut sit on it).
Attack:
- the closure figure (2027-01-03T23:18Z at coordinator cap 3 from 2026-12-23T23:30Z): recompute it with the plan's own tool, and the critical path;
- the delivery states the plan reads: check them against GitHub (merged, open under review);
- the two splits of text/verification groups;
- no planned group lost a finding: every finding, issue and check keeps exactly one group; every judged late finding is placed exactly once (6, plus 77 rows / 31 behaviours, plus 62 survivors);
- no carry to a merged or handed-off group; nothing private in the diff;
- the owner's text-ordering order below, including its missing after-edges.
Also list whether these are placed (they arrived after the cut was written; if not, say so as a required addition, they do not by themselves block): (1) D15.md step 1 takes the newest tag, but archive tags sit there too: filter vX.Y.Z; (2) dbg_bundle_gen.py synthetic rows have no version and an empty lifecycle, so the null control skips those parts; (3) debug_replay.py seed_stores starts every window from the final stores, so early anomalies replay with later learned state; (4) the D2.M5 catch-up findings (refs/heads/handoff/audit-r12-catchup-d2-m5, verification pending).
Publish verdict.md (first line `Plan review: approve <head40>` or `Plan review: revise <head40> <class>: <why>`) and ev/ (exactly one head file, ev/HEAD.txt) as a child of nothing on refs/heads/plan-verdict/r12-d5d6. Push nothing else, open nothing, then end.

---
Owner's order (2026-12-23), verbatim: "Make sure to plan any docs and texts fixes in an optimal way during the round, since some of our planned groups might change the behaviour the docs describe."
It binds the architect job that places the late D5/D6 findings AND the existing R12-TEXT-* and docs groups, and the delta plan review:
1) For every text finding (docs, README, strings, translations, card texts, code comments) name the behaviour or file it describes and every open or planned group that changes it (roster file lists, design notes, open PR diffs).
2) CHANGES AHEAD: the text is written by the group that changes the behaviour, as a carry in that group's brief, if it has not handed off; otherwise it goes in a text group with an `after` edge on that group. Never earlier.
3) STABLE: no open or planned group touches it. These go in early text groups, batched per file or area so that each file is edited once and conflicts are avoided, and only when the drain leaves room.
4) A wrong text that could make a user act wrongly now goes first, whatever its class, even if it needs a second edit later.
5) One final text verification group, after every user-facing change and before the round's last stamp, re-checks each text finding against the code as merged. No feature or fix lands after it without its own text.
6) Findings already judged are re-worded to the behaviour as it will be, and duplicates between a text finding and a behaviour finding are closed by the behaviour fix.
7) Output a table: finding | describes | changed by | placed in | after. The plan review attacks the missing edges.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `planreview-d5d6`