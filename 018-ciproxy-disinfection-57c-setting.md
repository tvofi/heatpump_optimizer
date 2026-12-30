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

# ciproxy-disinfection-57c-setting

Decision: whether the setting heat_pump_max_outlet_temp at 57, with disinfection off, removes the in-window hot water shortage on the 57 C pump.

THE COORDINATOR'S RULING, 26 December, both arms read (v11.2.0 and D2 alike: missed 0.57 with disinfection on; off 20.58 / 49.56 and 18.15 / 50.38, almost all outside the use windows; inside 0.76 / 6.48 and 0.68 / 5.88): the low 0.57 of v11.2.0 is a side effect of its cycle that never ends and keeps the pump on the tank all week. No D2 row. r6 (2c4d51f6) is judged on this pump against the same tree with disinfection off, plus: water missed INSIDE the use windows not above v11.2.0 with disinfection on beyond the null. The in-window figures decide. Added: the program has a setting for this pump (heat_pump_max_outlet_temp), used by the plan once set; this box measures the same two houses with it at 57 and disinfection off.

This box: two arms, v11.2.0 (ab7f45c2ad693af71ac60614e56cfc76a5e91581) and r6 (2c4d51f60e0283d16a77a14e8c31b80d39da5e40). tvofi/heatpump_optimizer. Read-only except the one result ref: no pull request, no other push, no repair, nothing re-recorded. Post your comms INIT line first.

Setup: `git fetch -q --unshallow --tags origin; git fetch -q origin main refs/heads/handoff/r12-owner-disinfection-cycle`. Two detached checkouts outside each other: H at 2c4d51f60e0283d16a77a14e8c31b80d39da5e40 (the harness) and a T per arm (for r6, H is T: use one). A commit you cannot fetch: VERDICT: SETUP-REFUSED. Canonical environment as .github/workflows/ci.yml sets it up. Nothing else on the box.

Save the script below as /tmp/p57.py and run `cd H && python3 -I /tmp/p57.py` (it must print PATCHED; anything else: VERDICT: SETUP-REFUSED with the assertion). It only adds counters and a seeded price perturbation of at most one part in a million to the harness.

```python
import re,sys
p="dev/audit/harnesses/disinfection_cycle.py"; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('    async def go():\n        nonlocal short,under,T,R,hotm,spm,rmin,rsum,cred,first,peak\n',
'''    seed=int(os.environ.get("HPO_SEED","0"))
    if seed:
        import numpy as np
        g_=np.random.default_rng(seed)
        co._prices=[{k:(v*(1+1e-6*g_.uniform(-1,1)) if isinstance(v,float) else v) for k,v in p.items()} for p in co._prices]
    from heatpump_optimizer.const import DEFAULT_DHW_WINDOWS as W_
    hm=lambda x:int(x[:2])*60+int(x[3:5])
    wins=[tuple(hm(y.strip()) for y in part.split("-")) for part in W_.split(",")]
    c=dict(missed_in=0.0,missed_out=0.0,tank_starts=0,pump_starts=0,bill=0.0); was=[False,False]
    async def go():
        nonlocal short,under,T,R,hotm,spm,rmin,rsum,cred,first,peak
''')
sub('            hotm+=tank; spm+=space; ',
'''            at=t.hour*60+t.minute; inside=any(a<=at<b for a,b in wins)
            c["missed_in" if inside else "missed_out"]+=max(low-T,0)/60
            c["tank_starts"]+=bool(tank and not was[0]); c["pump_starts"]+=bool((tank or space) and not was[1]); was[:]=[tank,tank or space]
            price=next(v for v in co._prices[min(m//60+2,len(co._prices)-1)].values() if isinstance(v,(int,float)))
            c["bill"]+=price*(tank or space)/60
            hotm+=tank; spm+=space; ''')
sub('return name,dict(on=','return name,dict(seed=seed,windows=W_,**{k:round(v,3) for k,v in c.items()},on=')
off='{**FREE,"dhw_legionella_enabled":False}'
assert s.count(off)==2
s=s.replace(off,'{**FREE,"dhw_legionella_enabled":False,"heat_pump_max_outlet_temp":57.0}')
sub('return name,dict(seed=seed,','return name,dict(outlet_read=co._ctx._thermal_params.pump_max_outlet_c,seed=seed,')
open(p,"w").write(s); print("PATCHED")
```

Run, from H, for each arm, seeds 0 then 1 (two draws): `HPO_SEED=<s> python3 dev/audit/harnesses/disinfection_cycle.py --tree <T> --hours 168 --only "disinfection off" --jobs 2 > <arm>-seed<s>.log 2>&1`, detached. Each run has two rows, the two houses with disinfection off and the setting at 57; outlet_read must read 57.0 in every row (else VERDICT: SETUP-REFUSED). All four runs are owed. A row with ERR is a failure: quote it.

Result: push refs/heads/ciproxy/disinfection-57c-setting with the logs, the patched harness and RESULT.md, after each arm's seed 0 and again at the end. RESULT.md: first missed_in and missed_out per house x arm over the two draws; then one table, a line per house x disinfection x seed, with missed_in, missed_out, water_short, water_short_days, tank_starts, pump_starts, bill (price-weighted running hours at equal power, not money), peak (store temperature reached), credited; the windows used; commit, python and numpy versions, seconds per row. Replace host paths. Last line `VERDICT: PASS` if every started run ended rc 0 with two rows and no ERR, else `VERDICT: FAIL`. Then end.

LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-disinfection-57c-setting`