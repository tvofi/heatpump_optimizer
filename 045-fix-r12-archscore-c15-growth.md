Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Whenever the script writes `VERDICT: FAIL`, the line above it names the reason (the command, its rc and the failing line); a FAIL with no named reason is a broken script.
Every script or command that ends with rc other than 0 is published in RESULT.md with its name, every FAIL line with the 3 lines after it, and its last 40 lines, each of those behind `    | ` so that none reads as a line of the record. That holds for the scripts inside another command too: tools/coverage/coverage_tree.sh prints only `ran tests/<s>.py exit=<rc>`, so read $W5P_WORK/out/scripts.tsv (script, rc, seconds) and take $W5P_WORK/out/logs/<s>.log of every script with rc other than 0, also when the command itself ends with 0. Keep one W5P_WORK for the whole script: the coverage ratchet reads the coverage.json the measuring step wrote.
In a whole test also run `python3 -I tools/audit/fold_ledger.py check` on the merged tree as it is (without the wave-script job's restore of tests/entities.py from the base), besides that job's own steps.
A WHOLE test also runs every run step of governance.yml's wave-script job (seconds each) and the diff-scoped instrument-self-tests steps, unless a named -it part of the same head does. The line UNRECORDED-BARRIER for N-instrument-locator from fold_ledger.py is inherited from main d46b45d3: name it as inherited, not this PR's failure.
VERDICT RULE (binding, overrides any other wording in this brief): RESULT.md starts with `VERDICT: INCOMPLETE`. `VERDICT: PASS` is written only by the last step of the script, after every planned command has run and each has rc 0. A stage published before that (a ref with -r1 and the like, or any record that does not hold every command this brief names) ends in `VERDICT: PART-PASS <name of the stage>`, never in a bare PASS, and no record holds two VERDICT lines. The EXIT/TERM trap publishes what ran and NEVER writes PASS. A list of the planned commands stands at the top, each with its rc or NOT RUN.
HOW TO RUN (binding, overrides any 'wait with sleep' wording below): the session refuses repeated check-type calls, so never poll. Write ONE script that does everything: checkout, merge as this brief says, every command with its rc, then writes RESULT.md (head=, target=, main=<sha>, tree=, each command and rc, FAIL lines, VERDICT line), commits and pushes it to your result ref. Publish at the end also after a failure or a time limit, through a `trap` on EXIT/TERM, naming which scripts finished and which did not run (never FAIL for one that did not run). Start the script once in the background (run_in_background), then END YOUR TURN; the completion notice wakes you. No sleep/tail loop. Never set FRUGAL_ALLOW_INLINE.
A result with any NOT RUN step is never PASS: end with VERDICT: NOT RUN and the list. Run every command your brief names, by its command; do not choose a subset.
ENVIRONMENT (binding): a test script run outside tests/run.sh needs `PYTHONPATH=tests/hastub`, as CI sets it, and nothing more; tests/run.sh needs none. Without it homeassistant is missing; with custom_components in it features.py fails the check `_bootstrap drops the package directory`, a red of the box alone. For a red suite publish every line that starts with FAIL with the 3 lines after it, never only the count. homeassistant is never installed. Set it in your script for every command; a step that failed with ModuleNotFoundError homeassistant is re-run, never reported as not run or red.

# fix-r12-archscore-c15-growth: the architecture score does not end on batch D's tree

Model: sonnet because the fault is located and the oracle is exact.
Decision: whether D2's pull request can be measured by the architecture score at all.

tvofi/heatpump_optimizer, under dev/governance/roles/fixer.md; read it and CLAUDE.md. Call the owner tvofi. No pull request. Your one result ref: refs/heads/handoff-wip/r12-archscore-c15-growth. Post your comms INIT line and one heartbeat first. `git fetch --unshallow --tags origin; git fetch origin main refs/heads/handoff-wip/r12-batch-d-checks refs/heads/handoff-wip/r12-d2-bld4`.

Facts (ref ciproxy/d2-vecgrow 195f9b77a4, read it): metric hub_solve_writes of tools/audit/archscore ends in 24 s and 400 MB on main 381da76e7e8f303993c2fafa6b79775b8ae1e422, runs into the 4 GB cap after 367 s on batch D 4a44a6f34277cbe03b5208247b718418bf136c6e, and takes 9 s there with ARCHSCORE_ABLATE=C15.

One cell is one process from the tool's root: `timeout 900 bash -c 'ulimit -v 4194304; exec /usr/bin/time -v env PYTHONPATH=tests/hastub python3 -c "import sys,json; sys.path.insert(0,\"tools/audit/archscore\"); import vector; print(json.dumps(vector.measure(sys.argv[1], only={sys.argv[2]}), default=str))" TREE hub_solve_writes'`.

STEP 1, stop if it answers: run that cell with the tool at 2c2573aae300af1034f8486210f57f7fe40d44b0 (the pending score change) on the tree of refs/heads/handoff-wip/r12-d2-bld4 (D2's newest build, it contains 622c2fd7). If it ends under 60 s and 1 GB, publish that with the value and end.
STEP 2 otherwise: find which part of C15 grows (paths counted one by one instead of a reached set, a memo missing, a cycle walked again) and repair it in the tool, simply and generally: no cap, no timeout, no list of names. Base: 2c2573aae3. ORACLE: every metric of vector.measure byte-identical before and after on main 381da76e7e8f303993c2fafa6b79775b8ae1e422, v11.1.0 638ef80fdb1f990188cb8d0341f410251e81b5bf and the round start 8178ae9f; the tool's own self-test green; a new self-test case that grows without the repair and ends with it; and hub_solve_writes on D2's tree under 60 s and 1 GB, with its value and the list of writers printed. Failing test first. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push helper.

Publish the commit(s) on that ref together with RESULT.md (the cells run, seconds, peak memory, the oracle's comparison, the head40); host paths replaced; read the ref back from GitHub. A reviewer follows. Then end.

LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-archscore-c15-growth`

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-archscore-c15-growth`