Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# rca-features-model-red

Model: opus because it must separate a real heat balance fault on main from a test that waits for other code
Decision: whether main has a physics fault that must be repaired before v12.0.0 without waiting for Batch R + Combi.

tvofi/heatpump_optimizer, main at 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. tests/features_model.py is red there. The other team says that all of it waits for Batch R + Combi (refs/heads/handoff/r12-batch-r-combi, 85255cf1e33cd19cdf69dc060c69cabedecd3052), which replaces the functions the test names. Most failing lines fit that. These do not obviously:
- "hybrid source, single-zone step: with the tank at the return the slab gets the whole curve delivery from the source and the tank keeps the pump's heat less its loss [emitters 7.683333 want 7.683333, source 6.586856, tank 1.871826 want 2.968303]"
- "hybrid source: a hold under the curve lifts to the curve; ..."
- "a direct slab sums the floors' losses, with no radiator share in its curve"

1. List every failing check of tests/features_model.py at main: stale name, or product behaviour?
2. For the behaviour ones: which commit turned each red (follow it back through the merges since v11.3.4), and was the product changed, or the test? Is the check right physically? Do the balance by hand.
3. Does a shipped version (v11.3.5) or main lose or invent heat in a real installation with a hybrid source or a direct slab: which installation, how much per day, does it change the plan? Null: an installation without either.
4. Does Batch R + Combi cure it, by the product or by changing the check?
5. If main is wrong: the smallest repair, with its failing test, as patch.diff.

Full history first. PYTHONPATH=tests/hastub. No pull request, no comment, no push but your result ref. Publish to refs/heads/probe/pre-t-features-model-red an orphan commit with RESULT.md: first line `product-fault`, `test-only` or `inconclusive`, then the table, the balance, the limits; INCOMPLETE in the first lines until the end. Replace home and temporary paths by a placeholder. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `rca-features-model-red`