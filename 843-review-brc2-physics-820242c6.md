Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-brc2-physics-820242c6

Model: opus because it judges whether a new tank and room model may plan real houses
Decision: whether Batch R + Combi may merge, physics part.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head under review: 820242c65bb0f6e8631a0d9b985768e3d2442776 (refs/heads/handoff/r12-batch-r-combi; if the branch has moved, review this head and say so). It stands on a5b4956115 (refs/heads/handoff/r12-g2-g1-joined), which is reviewed elsewhere: review `git diff a5b4956115a9a399e00bf0a157b2f22779569653...820242c65bb0f6e8631a0d9b985768e3d2442776` only.
Contract: dev/governance/roles/fix-review.md. You wrote none of it and commit nothing to it. Round 1 was "changes needed"; its records: `git ls-remote origin 'refs/heads/probe/pre-batch-r-combi-*' 'refs/heads/probe/pre-t-*'`. Read those that touch your part, run THEIR harnesses at the new head, never the fixer's. The builder's statements are claims, not evidence.
A second reviewer reads the other part at the same time. Look at behaviour first; paperwork is a note. Owner's rules: optimisations stay simple and general, no special case per house or row; a small slowdown does not hold a merge; no working function is deleted to fit a limit.

Your part: thermal_model.py, dhw_planner.py, legionella/running_cycle, optimizer.py, valve_store.py, emitters.py, sysid.py and their tests.
1. B1: a disinfection due in a house with an entered store maximum under 60 C: is the maximum held in plan and control, in all combi forms, and does the cycle still reach its goal where it may?
2. B4: at -15, -5 and 5 C, rooms on a directly fed slab hold their target as on a5b4956115; compare the valve law function by function with main, and name any other correction of main that this branch loses.
3. The known live installation with its layered combi store must not be worse than on v11.2.0 (ab7f45c2ad) or v11.3.5: cost with the end heat counted, K.h of tap under 45 C, rooms, store maximum. Harness: refs/heads/design/r12-owner-combi-layered at dad7d929e6 (proto/r4), or the finished one under refs/heads/probe/pre-t-combi-without-batch if it is there. Set-up figures only in what you publish.
4. Heat balance of store, pipes and rooms over a day closes; winter with a small directly fed group; the 23 C room ceiling; return after 60 h away.
5. The prepared-plant step in sysid.py gives the same trajectories as before (houses with one, two and more zones; long and short steps) and the same learned values; solve time against 2ac50c3b08, named, not blocking under 1.5x.
6. Null: a house with radiators and no combi store plans as on a5b4956115.

Small parts side by side; about a minute per measuring script unless a sound answer needs more. Publish interim states early. Publish to refs/heads/probe/pre-t-review-brc2-physics-820242c6 an orphan commit with RESULT.md and harnesses: first line `Fix review: approve 820242c65bb0f6e8631a0d9b985768e3d2442776` or `Fix review: changes needed 820242c65bb0f6e8631a0d9b985768e3d2442776`, second line INCOMPLETE until the end; findings worst first, each with file:line, the house it hits, a number, how to see it, the smallest repair and a `Carry:` line; then what held; then what was not covered. No personal data, placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-brc2-physics-820242c6`