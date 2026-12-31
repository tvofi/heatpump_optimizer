Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-last-five

Model: sonnet because each point has its cause, its place and its check named by a reviewer.
Decision: the last red checks of the big batch before its whole test run.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Base: 6b919c78661a6a579706242e817748b8000ab7a9 on refs/heads/handoff-wip/r12-brc-tests-last (the frozen big batch 948da55b12 plus test repairs). No pull request; one commit per point, pushed as soon as it is proven. Reports: 3946b0024e24c882a129c54295db7930be931a80 on refs/heads/probe/pre-t-brc-on-m2-final; 0336085ad521c30fcba53b209cae3423b82e2c98 on refs/heads/probe/pre-t-review-brc4-rest-948da55b.
Interpreter: /opt/hpo/venv-ci/bin/python with PYTHONPATH=tests/hastub from the checkout root; install nothing.
1. FIRST, the one production change: settled-bend.patch of the first report (valve_store._settled_groups leaves out the radiators' bend). Apply it as it is, with its pin; repro/settled_bend.py before and after; the pin's mutant dies. Then the 18 scenarios and 25 random houses of refs/heads/probe/pre-t-brc-structure-pay (36bc897e92): which plans move, by how much, and is each at least as good? If one gets worse by more than 0.1 %, say so at the top and go on.
2. tests/optimality.py: the cell dhw|one|winter_narrow|shoulder gets a stated limit in _CERT_BARS of 0.16 % (measured 0.147 % on both kernels; the plan itself is 0.6 % cheaper than before). Decided by the lead; the reason stands beside it.
3. docs figure dhw-demand-windows.svg: draw it anew with the repository's own generator; tests/doc_claims.py green; look at the picture and say what moved.
4. tests/card.mjs near 18219 and 18521: the external hot-water station is asked for again in the process view, as at a5b4956115; a mutant that draws a tank instead must die.
5. tests/setup_outcomes.py: the combi fixtures answer with combi_store, so that its self-test (87 arms) is green and a combi hybrid house is really driven.
Then whole, side by side: optimality, doc_claims, card.mjs, setup_outcomes (self-test and run), guard_pins, features_model, physics_metamorphic, structure, comment_ratchet, closure.py canonical: exact rc and last line.
Your result refs are exactly refs/heads/handoff-wip/r12-brc-last-five and refs/heads/probe/pre-t-brc-last-five (RESULT.md, first line INCOMPLETE until done).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-last-five`