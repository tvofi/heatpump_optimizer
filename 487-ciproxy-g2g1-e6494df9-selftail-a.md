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

# ciproxy-g2g1-e6494df9-selftail-a

Decision: whether fix/r12-main-repair at e6494df9 may merge into round 12 (instrument self-tests; GitHub passed steps 1 to 139 of this job and was cut at its 45-minute limit; these are the steps it never reached).

tvofi/heatpump_optimizer. Read-only except your one result ref: no pull request, no other push, no repair, nothing re-recorded. Post your comms INIT line and one heartbeat first. `git fetch -q --unshallow --tags origin; git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:whole.py > $HOME/whole.py; git fetch -q origin refs/heads/fix/r12-main-repair && git checkout -q --detach e6494df9f1ae41f006d10eac922fbf4f9bd0d47b` (it must be that commit, else VERDICT: SETUP-REFUSED).
Write $HOME/plan.txt with exactly these lines. If a command does not exist at that head, take its present form from .github/workflows/tests.yml and say so:

    prep :: python3 -c 'import os,yaml;ids="ci-predictor prepr open-pr pr-args update-pr".split();rt=os.environ["RUNNER_TEMP"];open(rt+"/selftest-scope.txt","w").write("\n".join(ids)+"\n");s={x.get("id"):x for x in yaml.safe_load(open(".github/workflows/governance.yml"))["jobs"]["instrument-self-tests"]["steps"]};[open(rt+"/step-"+i+".sh","w").write(s[i]["run"]) for i in ["launch",*ids,"unread"]]'
    self-test launch :: bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-launch.sh"
    self-test ci-predictor :: bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-ci-predictor.sh"
    self-test prepr :: bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-prepr.sh"
    self-test open-pr :: bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-open-pr.sh"
    self-test pr-args :: bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-pr-args.sh"
    self-test update-pr :: bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-update-pr.sh"
    self-test unread :: bash --noprofile --norc tools/ci/selftest_step.sh "$RUNNER_TEMP/step-unread.sh"


Run, detached, to a log, from the repository's root: `python3 $HOME/whole.py run --ref ciproxy/ciproxy-g2g1-e6494df9-selftail-a --head e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --from fix/r12-main-repair --plan $HOME/plan.txt`. It merges main, checks and repairs the box, runs the plan and publishes RESULT.md and the logs as it goes; do not write a record of your own and do not choose a subset. Its verdict PART-PASS is the expected good end. Nothing else runs on the box beside it. No red is known or excused at this head. If a script ends in a traceback, say so at once in a comms line. In your DONE report the last line and every line whose rc is not 0, with its FAIL lines. Then end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `merge-1`