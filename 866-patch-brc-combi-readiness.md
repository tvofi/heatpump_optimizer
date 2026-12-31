Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# patch-brc-combi-readiness

Model: opus because it repairs how the solver searches, in a new engine, without a special case
Decision: whether Batch R + Combi can merge; its engine review blocks on this planner fault, and its builder takes the patch over.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head: 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc (refs/heads/handoff/r12-brc-engine-fixes, frozen). Work in progress on top of it, which your patch must also fit: refs/heads/handoff-wip/r12-brc-ckpt2.
The fault: refs/heads/probe/pre-t-review-brc3-engine-22fe976d at bf47ce740a, RESULT.md finding 1, with harness/plan_reds_cells.py and out/cells_head.out. A combi store (200 l + 300 l from 50 C, 0 C outdoors, 12 h) has to stand at 55.88 C at step 23 and stands at 55.03. The solve says optimal, yet a plan with an earlier charge has no miss and costs less in all six cells without an outlet limit (18.05 against 16.44 in the first). main has no miss. The check: tests/features_plan.py:11092, :11112, :11117, :11181, :11238.

1. Reproduce it with the finder's harness unchanged. Find out why the search never tries the earlier charge: the start plans, the repair of missed hot water, the acceptance rule, the bounds or the derivative. Show the line.
2. Repair the cause in one general way that holds for every store and any number of zones. No special path for a combi store, no threshold, no list of cases, no extra tries that only hide it. Owner's rule: solver changes stay simple and general, and no kind of house may get worse.
3. With an outlet limit of 55 C no plan without a miss exists; the best found by hand is 0.10 K short and the shipped plan 1.24 K. Say what your repair gives there. If the check asks for what cannot be had, propose the check's right question; do not change it silently.
4. Proof, before and after: the eight cells of the harness; every scenario of tests/stress.py with its evaluations and time; tests/features_plan.py, features_dhw.py, features_model.py, optimality.py, physics_metamorphic.py and backtest.py whole; a null: houses without a due charge keep their plan. Run independent scripts side by side, but never beside stress.py. If a plan of another scenario moves, give its objective before and after. No budget, floor, limit or exemption is changed. The search must not grow dearer: evaluations summed over the sweep, before and after.
5. If no such repair exists, say so with the numbers and give the smallest honest alternative.

Publish early and often to refs/heads/probe/pre-t-patch-brc-combi-readiness: patch.diff (applies to the head with `git apply`, and say whether it applies to the work in progress), a test that fails without it, RESULT.md with the tables, every command with return code and last line, and what was not run. First line `patch ready`, `no patch` or INCOMPLETE. You will not review this batch. The other findings of that review belong to the builder; leave them. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `patch-brc-combi-readiness`