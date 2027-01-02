Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-last-repairs

Model: opus because it is the last product change before a release, in the hot-water planner.
Decision: `Fix review: merge <sha>` for the last repairs before v12.0.0, or what blocks them.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Head f2d7113d32923f7956b41aa1b7b0f9d72a417d03 on refs/heads/handoff-wip/r12-last-hold-speed, base e8abc421c1b92c34d0c03020c4e1b03354bd2833 (pull request 5033, which merges first). The fixer's report grows on refs/heads/probe/pre-t-last-hold-speed.
1. dhw_charges.hold_to_the_hour: no plan may move. Compare plans, charges and costs before and after with a harness of your own over at least 200 houses (every kind of store, one to three zones, humidity, draws, heat beside, price seeds the fixer did not use) and the 55 stress scenarios, to the last bit. Read the proof that a step of the walk never needs a later one, and try to break it.
2. tests/replay.py --one tests/replay/synthetic-dhw-only.json: cpu_ratio at both heads (budget 2.708).
3. The retired notice combi_store_direct_slab: v11.3.5 raises it as persistent. Show on the Home Assistant stub that it is gone after an update and that no other notice of v11.3.5 stays without a text.
4. The anchor F01 in tools/audit/classes/p2_fact_twice.py goes +1; the README lines are true (tests/doc_claims.py).
5. One planted fault per new line; each turns a test red. No budget, claim file or golden moved. The fourth-party question: is any line more than the repair needs?
6. guard_pins, features_dhw, features_plan, structure, comment_ratchet, class_ratchet, closure check, entities.py, mutation_table --scope changed --max 0, joined with main dfbf802919 and e8abc421c1.
If the head moves while you work, take the difference too and give the verdict at the new head. RESULT.md on refs/heads/probe/pre-t-review-last-repairs, first line INCOMPLETE until done, then the verdict line with 40 characters. No pull request, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-last-repairs`