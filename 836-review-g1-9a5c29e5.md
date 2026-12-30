Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-g1-9a5c29e5

Model: opus because it is the independent adversarial review of a change in the optimizer's search
Decision: whether the revert of #5026's start doubling may merge into round 12.

tvofi/heatpump_optimizer, refs/heads/handoff/r12-g1-5026-revert at 9a5c29e58e436c1702d91cca118df9f8e354b911 (author seat 2fef287d of the other team; you wrote none of it). Base main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. Full history first (`git fetch --unshallow --tags origin`). The branch will be joined with refs/heads/handoff/r12-g2-ist-closures (7444da32766b, tests and closures only); that is not part of this review.

Follow dev/governance/roles/fix-review.md from main. #5026 (merge 78d4d388f6d) made the solver refine every raw start and run a continuation for each; stress.py and features_plan.py went red. This branch takes that part back.
1. Is it a true revert? Compare optimizer.py's search with the state before #5026 (78d4d388f6d^1): every difference that remains, and whether it belongs to #5026's other, wanted parts. Was anything else lost, from #5026 or from another merge?
2. _start_anchor: it is removed as resurrected by mistake. Find who removed it first and who brought it back; is anything still calling for what it did?
3. Which plans get worse than on main now, and by how much: one and two floors, with and without hot water, direct slab, combi, n zones. Prices, comfort and hot water separately. #5026 closed a gap in one two-floor case; name that gap again with its number.
4. Tests: tests/features_plan.py loses many lines. Is any check deleted or loosened that guarded something still true? Each expected value that changed: from what to what, and why is the new one right?
5. The guard pins and the README row.

Run what you need in small parts, side by side where the box allows; solver timings alone on the box. No full suite. No pull request, no comment, no push but your result ref. PYTHONPATH=tests/hastub for scripts outside tests/run.sh. Publish to refs/heads/probe/pre-t-review-g1-9a5c29e5 an orphan commit with RESULT.md and your harnesses: first line `Fix review: merge <full head>` or `Fix review: changes needed <full head>`, then findings worst first with file:line and how to see each, then notes, then what you did not cover. Mark it INCOMPLETE in the first lines until the end. Replace home and temporary paths by a placeholder. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-g1-9a5c29e5`