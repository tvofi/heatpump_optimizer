Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model opus. Read CLAUDE.md, dev/governance/roles/fixer.md and dev/governance/rules/ first. Call the owner tvofi. CRITICAL PATH. Post your comms INIT line first; publish DONE with each head40 and end the session, no more signs of life. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first.

You repair batch D's structure and text reds in tvofi/heatpump_optimizer. One opus seat.

BASE: 86a1a3054b96dc21b381faa8eed9b2cb17489507 (`handoff-wip/r12-batch-d-solver`). Box record of the reds: ref `ciproxy/batchd-86a1a305-c`.

1. STRUCTURE (`python3 tests/structure.py`; compare with main 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c and with batch C, `handoff-wip/r12-batch-c-work` 79676ccdc0c1c6ec6f6a15619e385ca2af0e18e9): class_excess_loc +19, functions_cc_over_15 +1 (25 against 24), module_excess_loc +67. Pay these in code. No budget is raised anywhere.
   - Name the one new function over complexity 15 first, and split it by meaning: a part that has a name and a rule of its own, never a cut at a line count.
   - The module and class lines go down by moving code to the module that owns it, by sharing what is written twice, or by deleting what nothing reads. No working function is removed to fit. Comments are not cut to fit.
   - Behaviour is the same to the last bit: for each function you move, show old and new give equal answers on the cases its tests hold. Do not touch the order of the search in optimizer.py, nor dhw_charges.py's repair of the caps; another seat works on both. Ask before you move anything out of them.
   - Rows that became better are recorded as measured, never lower than measured and never higher than main's.
   - `tools/audit/archscore/` before and after: the score must not read worse. Give the dS line.
2. doc_claims: two sentences over 40 words in custom_components/heatpump_optimizer/zone_groups.py. Two sentences each, same meaning.
3. harness_headers: the two header values of h9_batch_cost_loop.py, and the "pin" walk written out in duty_switch_seeded_descent.py, which has to use the shared one.
4. ci_ratchet gave rc=2 after 0 s: say why (a missing argument of the box, or a real red).

RUN before you hand over: structure.py, doc_claims.py, harness_headers.py, typing_ruler.py, tests/features_cycle.py, and every feature script whose closure in tests/closures.json holds a file you changed.
A pinned line you change makes its row in tests/mutation_ledger stale: list the rows, do not write new ones.
DELIVER: commits on the base, on branch `handoff-wip/r12-d-structure` (never on batch D's branch, never a pull request). Pinned identity of the repository, no attribution line, no home path, no tool name. The commit body says what was paid where, with the numbers before and after.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-batch-d-checks-structure`