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

# ciproxy-batch-g-selftests-29f5879b

Decision: whether batch G's selected self-tests pass with the #4935 repair merged in.

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except your result ref. THE SCRIPT EXISTS (binding; overrides "write ONE script", the order of the commands and the shape of the record in this brief): `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:whole.py > $HOME/whole.py`. It does the checkout and the merge, checks and repairs the box (every pinned module, the coverage job's tracer, node, strace), runs the plan in a fixed order with the short required steps first, publishes RESULT.md and the logs to your result ref as it goes and from a trap, and writes the one VERDICT line. Do not write a script of your own and do not change this one.
1. Write $HOME/plan.txt, outside the checkout: every command this brief names, one a line, none left out; `<name> :: <command>` names a line. `@wave` stands for all steps of governance.yml's wave-script job with the fold_ledger check, `@coverage` for the coverage job's measuring step, `@selftests` for the instrument self-tests the diff selects (do not list them yourself). Name the closures lines `derive_closures :: ...` and `closure-check :: ...`, the second reading the folder the first wrote under $RUNNER_TEMP. For "<main>" write $PINNED. A WHOLE test also holds `@wave` and `@selftests`. A plan that lacks a step every whole test owes ends in PART-PASS and names it; that is no pass.
2. `python3 $HOME/whole.py order $HOME/plan.txt` prints the order: read that nothing is missing.
3. Start it once, in the background, from the repository: `python3 $HOME/whole.py run --ref ciproxy/<your result ref> --head <the full sha> --from <the branch the brief names, or refs/pull/<n>/head> --plan $HOME/plan.txt > $HOME/whole.log 2>&1; touch $HOME/done-whole`. Add --no-merge only when the brief says to test the head without main. Then wait as CLAIM.md says (wait_for.sh on $HOME/done-whole) until DONE. Never set FRUGAL_ALLOW_INLINE.
4. A `BOX: missing <name>` line means this machine lacked a program or a module: that is never a FAIL of the pull request, and the record says INCOMPLETE. Do not edit the record. If a step cannot be said in a plan line, say so in your DONE line.
A test script run outside tests/run.sh needs PYTHONPATH=tests/hastub and nothing more; whole.py sets it. homeassistant is never installed.



Ref ciproxy/batch-g-selftests-29f5879b, head 29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d from refs/heads/handoff-wip/r12-batch-g-pins3 (else VERDICT: SETUP-REFUSED), merged by the script with d678adf52766be84630b83d237a4728b8d0cb50c (no further merge of main). $HOME/plan.txt has the line `@selftests`. In this job, instead of `python3 $HOME/whole.py run ...`, write $HOME/only.py, outside the checkout, verbatim as below (the one script of your own this job allows; whole.py stays unchanged), and run `python3 $HOME/only.py run --ref ciproxy/batch-g-selftests-29f5879b --head 29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d --from refs/heads/handoff-wip/r12-batch-g-pins3 --plan $HOME/plan.txt > $HOME/whole.log 2>&1; touch $HOME/done-whole`. The selection base is abdbc16458d5510bbc7f9ced2303a442cac5e439 (the RESULT main= line shows it); 90 steps are expected, say how many ran. The script puts mutant-driver-anchors first. PART-PASS is the good end: this is not a whole test; add no step. Report every line with rc other than 0 the moment you see it, in a PROGRESS line. Post DONE with the record ref and end.

```python
import sys, importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("whole", Path.home() / "whole.py")
w = importlib.util.module_from_spec(spec); sys.modules["whole"] = w; spec.loader.exec_module(w)
REPAIR = "d678adf52766be84630b83d237a4728b8d0cb50c"
SELECT_BASE = "abdbc16458d5510bbc7f9ced2303a442cac5e439"
oc = w.Test.checkout
def checkout(self, source, merge):
    if not oc(self, source, False):
        return False
    self.git("fetch", "-q", self.remote, "refs/heads/handoff-wip/r12-batch-f-anchors")
    r = self.sh("git", "-c", "user.name=hpo-fixer", "-c", "user.email=70032254+tvofi@users.noreply.github.com", "merge", "--no-edit", REPAIR)
    if r.returncode:
        self.stop = "CONFLICT with the repair head in: " + ", ".join(self.git("diff", "--name-only", "--diff-filter=U").split() or [r.stderr.strip()[-200:]])
        return False
    self.tree = self.git("rev-parse", "HEAD^{tree}")
    if SELECT_BASE:
        self.main = SELECT_BASE
    return True
w.Test.checkout = checkout
os_ = w.Test.selftests
def first(self):
    out = os_(self)
    a = [x for x in out if x[0] == "self-test mutant-driver-anchors"]
    rest = [x for x in out if x not in a]
    return rest[:1] + a + rest[1:]
w.Test.selftests = first
sys.exit(w.main())
```


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-batch-g-selftests-29f5879b`