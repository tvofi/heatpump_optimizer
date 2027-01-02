Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-softplus-check

Model: opus because it must tell a check that lost its meaning from a solver that lost its gain.
Decision: how the one red of tests/stress.py that is neither coverage nor time is settled before the big batch merges.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head: 948da55b12ecec673ed78b4488912f4f82f06f70 on refs/heads/handoff-wip/r12-brc-freeze, the big batch with its production code frozen. No pull request.
The red: "the descent's softplus threshold costs shoulder/tariff+pv+cycle's committed solve at most 0.9x the evaluations of the same solve on the hard hinge (R11-HOTFIX-SOLVE-COST)", 3450 against 3774, 0.914 (out/stress-head.log on refs/heads/probe/pre-t-measure-brc-frozen).
1. What was the check written against (its commit, the number then), what is it at main dfbf802919, at 2ac50c3b08, at f24cf262ab and at the head? One count is exact, so no repeats; but change the prices by a thousandth and the start by a hundredth of a degree, 20 variants each: how wide does 0.914 spread?
2. Does the softplus threshold still pay on the new engine? Evaluations and objective, softplus against hard hinge, over all scenarios of tests/stress.py and 40 random houses.
3. Then one of these, the smallest that is true: (a) the gain is there and one scenario is too narrow a witness: the check judges the gain over a fixed set of scenarios, and still goes red when the softplus is taken out or made ten times wider (show both); (b) the gain is gone: say what the product should do, with numbers, and change nothing in production.
Do not loosen 0.9 to fit 0.914, and raise no budget.
Your result refs are exactly refs/heads/handoff-wip/r12-brc-softplus-check (one commit on the head, tests/ only, if (a)) and refs/heads/probe/pre-t-brc-softplus-check (RESULT.md, first line INCOMPLETE until done). Work in parallel parts; checkpoint after each.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-softplus-check`