Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-brc2-rest-820242c6

Model: opus because it judges upgrades and learned state, where a fault is silent
Decision: whether Batch R + Combi may merge, everything but the physics.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head under review: 820242c65bb0f6e8631a0d9b985768e3d2442776 (refs/heads/handoff/r12-batch-r-combi; if the branch has moved, review this head and say so). It stands on a5b4956115 (refs/heads/handoff/r12-g2-g1-joined), which is reviewed elsewhere: review `git diff a5b4956115a9a399e00bf0a157b2f22779569653...820242c65bb0f6e8631a0d9b985768e3d2442776` only.
Contract: dev/governance/roles/fix-review.md. You wrote none of it and commit nothing to it. Round 1 was "changes needed"; its records: `git ls-remote origin 'refs/heads/probe/pre-batch-r-combi-*' 'refs/heads/probe/pre-t-*'`. Read those that touch your part, run THEIR harnesses at the new head, never the fixer's. The builder's statements are claims, not evidence.
A second reviewer reads the other part at the same time. Look at behaviour first; paperwork is a note. Owner's rules: optimisations stay simple and general, no special case per house or row; a small slowdown does not hold a merge; no working function is deleted to fit a limit.

Your part: config_flow.py, coordinator.py, sensor.py, stores and migrations, topology.py, the card, texts in all six languages, docs, tests, budgets, claims, closures, mutation ledger.
1. B2: saving any other field of the options never answers the combi question, in every path of the flow; the exchanger minimum check (N3).
2. Upgrade from v11.2.0 and v11.3.5 with stored options and learned state of houses with and without a combi store: nothing lost, nothing newly switched on, no crash; and a downgrade does not destroy the store.
3. Deleted code: about 3300 product lines go. List each deleted function that had a caller or a test on a5b4956115 and say where its behaviour lives now; name what is lost.
4. Tests: does each round 1 finding have a test that fails without its repair (put the fault back in a scratch tree)? Are checks loosened, skipped, or expectations bent to the new code without a reason?
5. The 18 may-drift claims in tests/golden/claimed_drift.txt: is each drift caused by this change and in the direction stated? Any budget raised? Is a limit met by reformatting instead of code?
6. The texts say what the code does; the diagram and card draw a combi store correctly for one and two zones.

Small parts side by side; about a minute per measuring script unless a sound answer needs more. Publish interim states early. Publish to refs/heads/probe/pre-t-review-brc2-rest-820242c6 an orphan commit with RESULT.md and harnesses: first line `Fix review: approve 820242c65bb0f6e8631a0d9b985768e3d2442776` or `Fix review: changes needed 820242c65bb0f6e8631a0d9b985768e3d2442776`, second line INCOMPLETE until the end; findings worst first, each with file:line, the house it hits, a number, how to see it, the smallest repair and a `Carry:` line; then what held; then what was not covered. No personal data, placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-brc2-rest-820242c6`