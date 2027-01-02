# PREP: R12-CLASS-CLOSE-GOV

Read at main 33fe6194ce6, plan c789cdac7bd, roster 9a6fa3a5d82 and the branches in flight on 2 January 2027, 01:12Z. "Carry n" is entry n, counted from 0, of the group's `carry` list.
READ: the line was read at main. RUN: run at main. CARRY: the roster's own words, not read again.
S = tools/audit/seat, C = tools/audit/classes, H = dev/audit/harnesses, A = tools/audit/archscore.

## 1. The work and its order
113 carries: 21 built, 20 moved, 7 dismissed, 65 open (48 to 112). Of the 65:
- 17 have only a title on origin (48 to 63, and 75): nothing can be built until their text is in the roster. Section 8.
- 14 need no code here: 64 to 71 are rulings that send the work elsewhere, 72 and 79 are built, 100 to 103 need a ruling or a reading. Section 7.
- 3 are being built on handoff-wip/r13-checks-say-red-wip: 104, 106, 107. Section 4.
- 4 are class closings: 76, 77, 78, 80. Section 6.
- 27 are work: 73, 74, 81 to 99, 105, 108 to 112.

Cut them into five pull requests:
| part | carries | can start |
|---|---|---|
| A, the orchestrator's tools | 83, 84, 85, 88 to 93 | today, if the lead releases this part from the group's `after` list: no branch in flight touches its files |
| B, checks and harnesses | 81, 82, 86, 87, 98, 99, 105, 109, 110 | after R13-CHECKS-SAY-RED and R13-POLICY-standin |
| C, the scorer | 94 to 97, 112 | after R13-MEASURES-HONEST |
| D, enumerators and register | 73, 74, 108, 111 | after the groups of section 2 |
| E, closings | 76 to 78, 80, 100 to 103, the class issues | last |

Carries 98 to 111 name R13-GOV-INSTRUMENTS as their owner, 94 to 97 and 112 name R13-ARCHSCORE-COUNTERS. Neither group is in the roster: the work is this group's, or the lead cuts them.

## 2. What waits for what
The `after` list holds R13-AUDIT-UNIVERSE, R13-CHECKS-SAY-RED, R13-POLICY-standin and R13-RECORDS-ONE-READER. Missing from it, first of all R13-MEASURES-HONEST:
| files | carries | wait for | why |
|---|---|---|---|
| dev/audit/config/class_ratchet.json | 74, 76 to 78, 80, closings | R13-MEASURES-HONEST, R13-WRITE-DOOR, R13-HOLD-LEDGER, the number door | all four edit it. The first makes a count BELOW its record a refusal and re-records N-order-coupling 5 to 2, N-record-before-send 3 to 1, N-solve-recompute 29 to 28, N-stale-step-actuation 26 to 25, P1 70 to 66, P11 19 to 18, P2 33 to 32 |
| A/counters.py, A/metrics/common.py | 94 to 97, 112 | R13-MEASURES-HONEST | edits both; reads `vars(x)` as `x.__dict__` |
| tests/harness_headers.py, tools/pr/prepr.sh, agreement.mjs, brief_lint.mjs, fold_ledger.py | 86, 105, 109, 110 | R13-CHECKS-SAY-RED | edits all |
| bugclasses.json, decision 0013, orchestrator.md | 93, 109, 111 | R13-POLICY-standin | edits them |
| S/record_row.py, S/ci-watch.sh | 87 | R13-RECORDS-ONE-READER | that group is this rule |
| C/n_registry_leak.py, C/n_unreleased_hold.py | 73, 74, 78 | R13-SEAM-LIFECYCLE; R13-WRITE-DOOR and R13-HOLD-LEDGER | rewritten there |
| the files that raise and clear notices | 76 | R13-NOTICES, R13-MESSAGE-PATH | the sites move |
| tools/replay | 109 | R13-REPLAY-HOME | rewritten there |
| H/r10_heat_meter.py | 98 | R13-SEAM-FEEDS | edits line 124 |
| zone_solver.py, optimizer.py, coordinator.py, sysid.py | 108 | R13-ONE-ENGINE-END, R13-SEAM-READINGS | hold the three copies |
Free today: S/orchestrator_tick.py, pr_cap.py, pulse.py, open_pr.sh, cloud_relay.sh, ledger.py, sweep_template.md, C/pkg_types.py, C/p7_dst_compare.py and the harnesses of carries 82 and 98 but r10_heat_meter.py. Two long file lists were read cut (policy stand-in, seam feeds): run `git diff --stat` against both before starting.

## 3. Part A: the orchestrator's tools

### Carries 92 and 91: the tick does not see a stopped, failed or dead train
Still true, and wider than written. RUN on `Tick.train` with a log as S/train.sh writes it (start line, `TRAIN STOPPED ci: #9 red: x`, last line `TRAIN_RC=1 end=...`, status in the file `rc`): nothing is flagged. With the shape the self-test invents (TRAIN STOPPED as the last line, status in `train.rc`): both flags. With `TRAIN_RC=0`: none.
Cause, READ: orchestrator_tick.py:590 looks for TRAIN STOPPED in the last line only, and train.sh:688 always writes TRAIN_RC after it; :592 reads `<log>.rc`, and train.sh:689 writes `$state/rc`. The carry knew the second half only.
Fix, one owner (`Tick.train`), in place of both reads (here `S` is the method's own section name):
```python
start = max((i for i, l in enumerate(lines) if l.startswith("train.sh: queue=")), default=0)
run = lines[start:]
stop = next((l for l in reversed(run) if "TRAIN STOPPED" in l), None)
if stop:
    self.line(S, f"last run stopped: {stop}", flag=True)
rc = next((m.group(1) for l in reversed(run) if (m := re.match(r"TRAIN_RC=(-?\d+)\b", l))), None)
if rc is not None:
    self.line(S, f"rc: {rc}")
    if rc != "0":
        self.line(S, f"last train exited {rc}", flag=True)
elif run and not live:
    self.line(S, "the last run in the log has no TRAIN_RC line and no train is alive: it died", flag=True)
```
Test, in place of the "TRAIN stop" arm of the self-test (line 3406), which pins the wrong shape:
```python
START = "train.sh: queue=q.json repo=o/r state=s pid=1 start=2027-01-02T00:00:00Z\n"
END = "TRAIN_RC={} end=2027-01-02T00:05:00Z\n"
def flags(text):
    log.write_text(text); t = tick(train_log=str(log)); t.train()
    return [x["text"] for x in t.findings]
a, f = check("TRAIN stop, as train.sh writes it", [
    ("a stopped run is flagged", any("last run stopped" in x for x in flags(START + "TRAIN STOPPED ci: #9 red: x\n" + END.format(1)))),
    ("its status is flagged from the log alone", any("exited 1" in x for x in flags(START + "step\n" + END.format(1)))),
    ("null: status 0 flags nothing", not flags(START + "TRAIN DONE\n" + END.format(0))),
    ("an older run's stop is not this run's", not flags(START + "TRAIN STOPPED ci: #9 red: x\n" + END.format(1) + START + "TRAIN DONE\n" + END.format(0))),
    ("no end line and no live train: died", any("died" in x for x in flags(START + "step\n")))])
total, failed = total + a, failed + f
```
Traps: the log is appended to across runs, so an old stop must not be flagged after a clean run. The docstring (line 27) names the `.rc` sibling: correct it. Second half of 91, a log older than the newest train folder: compare with the newest sibling `*/train.log` and flag the older one.

### Carry 93: the dispatch gate counts the wrong thing
READ: pr_cap.py:184 `dispatch_gate` counts roster groups in progress against HPO_WIP_CAP, default 6. dev/programme/RULINGS.md:203 to 206 has the cap as 20 open pull requests before a new group starts. `read_open` and `counted` are in the same file.
Fix: gate on the number of `counted` open pull requests against 20; `--over-cap` stays for critical-path groups. Delete WIP_CAP_DEFAULT and `wip_groups` with it, and the tick's `WIP: N/6` line (orchestrator_tick.py:645 to 669).
| open pull requests that count | result |
|---|---|
| 19 | passes |
| 20 | refused, the text names 20/20 |
| 20, with `--over-cap` and a reason | passes |
| the list could not be read | refused, never read as 0 |
| 3, with seven groups in progress | passes (refused today) |
Traps: sweep_template.md step (1) names both figures, leave one. This changes what a seat does: the owner approves it, and the sentence in orchestrator.md section 5 goes after R13-POLICY-standin.

### Carry 84: two lines of the tick
(1) READ `Tick.bus` (orchestrator_tick.py:359 to 371): standard error is dropped, so "bus.sh orphans unavailable (exit N ...)" (2658) names no cause. Fix: keep the first line of standard error in a field, print it in that finding, retry once on exit 1 without a summary. Standard error stays text to print, never data to parse. Test: a temporary folder whose bus.sh prints `REFUSE: origin unreachable` on standard error and exits 1 twice, the finding holds that line; null, one that answers on the second call gives no finding. A stubbed `_bus` returns before the subprocess and cannot test this.
(2) READ 667: "(at the cap: do not dispatch a new group; ...)". orchestrator.md section 5 lets a ready critical-path group start over every cap. Fix the text: "no new group but a ready critical-path one". Goes with 93; if 93 deletes the line, this item goes with it.

### Carry 85: a second list of closed stages
READ: orchestrator_tick.py:224 `DEFERRED_STAGES = ("deferred", "refused")`, used at 1672 and 1675; roster_lib.py:110 owns `DISPOSITION`. Fix: take the words from roster_lib and delete the tuple. Trap: `absorbed` is a disposition too (roster_lib.py:94 to 97); leave out FINISHED_STAGES, or every absorbed group prints "stays deferred". Test: a roster with one group per stage word; no disposition word prints "in progress".

### Carry 83: a pull request closed without merging leaves its handoff owed
READ: cloud_relay.sh `handoff_level` lists `--state merged` only, ledger.py knows open and merged; dev/audit/rca/N-orphaned-handoff.md:251 asks for a pull request "in any state". Fix in that one listing: closed pull requests with `mergedAt`, else `closedAt`, in the same two columns. The rule "at or after the tip's commit time" stays, so a later handoff commit is owed again. Test: three records (merged, closed unmerged, open) give two lines; closed after the tip, not owed; closed before the tip, owed. Check first with one call whether the closed listing of gh includes merged ones.

### Carry 90: the stuck-push alarm judges age only
READ: cloud_relay.sh `stuck_arm` (953 to 963): `if now - start <= (jlim if n in jobs else lim): continue`, then the line is printed. Accepted shape (triage P211): keep 900 s; report only when the processor time of the run's process tree moved by at most 0.2 s between two passes; an unreadable sample keeps today's line with `cpu=?`. Trap: the first sight past the limit has no earlier sample, so take the first one before the limit. Test: two held locks 901 s old, one holder computing, one sleeping: only the sleeping one is reported; an unreadable sample prints `cpu=?`.

### Carry 88: a reused branch can carry the previous pull request's text
READ: open_pr.sh takes `handoff-body/<topic>:BODY.md` as it is and puts a sentence with the new heads before the Head paragraph. That sentence names the right commit, so the wrong-head rule can no longer see a stale body. Fix: run that rule on the body as handed over, before the sentence is added (`policy_lint.mjs --pr-body` against the handoff's code head), and refuse on it. Test: a body whose Head names another commit is refused before any push; null, the right commit passes.

### Carry 89: a doubled standing seat
READ: pulse.py:287 prints `DUPLICATE seat <name>: <id> <id>` sorted by id, not by age; sweep_template.md step (1b) says only "restarted". Fix, text only, one sentence in (1b): on DUPLICATE, stop every id that is not the newest launch in the launch ledger, log the ids, and start nothing new while one is alive.

## 4. Part B: checks and harnesses

### Carry 86: nothing holds the body checks of CI and of `prepr.sh --body-check` together
READ: five calls in pr-contract.yml and one in arch-score.yml hand a grader the body file; the `--body-check` block (prepr.sh:2229 to 2285) calls body_line, carry_line, preflight_body, figures_check and figure_block_check. They agree today except arch-score, which has no stated reason. Test for tests/entities.py:
```python
BODY_STEPS = {
    "pr-contract.yml": {
        'policy_lint.mjs --pr-body /tmp/pr-body.md --head "$PR_HEAD" --base "$PR_BASE" --title "$PR_TITLE"': "body_line",
        "figure_lint.mjs --pr-body /tmp/pr-body.md": "figures_check",
        "figure_block.py verify /tmp/pr-body.md": "figure_block_check",
        "preflight.sh $INTENDED < /tmp/pr-body.md": "preflight_body",
        'carry_audit.py check --body /tmp/pr-body.md --branch "$HEAD_REF"': "carry_line",
    },
    # no twin: the score needs the base's tree and minutes
    "arch-score.yml": {'"$GATE" --base "$PR_BASE" --head "$PR_HEAD" --body "$RUNNER_TEMP/body.md"': None},
}

def body_parity(workflows, prepr):
    block = prepr.split('if [ "${1:-}" = "--body-check" ]; then', 1)[1].split("\nfi\n", 1)[0]
    bad = []
    for name, text in workflows.items():
        joined = re.sub(r"\\\n\s*", " ", text)
        lines = [l for l in joined.splitlines()
                 if not l.lstrip().startswith("#") and re.search(r'(?:--pr-body|--body|verify|<) "?\S*body\.md', l)]
        known = BODY_STEPS.get(name, {})
        bad += [f"{name}: no twin and no reason: {l.strip()[:90]}" for l in lines if not any(k in l for k in known)]
        bad += [f"{name}: gone or changed: {k}" for k in known if not any(k in l for l in lines)]
        bad += [f"{name}: --body-check does not call {t}" for t in known.values() if t and f"{t} " not in block]
    return bad
```
Controls: main reads []; dropping `carry_line "$2"` from the block, changing one argument of the carry step, and deleting the arch-score row each read one misfit. Trap: budget-raise-gate.yml reads the body inside its program, on no run line: name it in the table by hand.

### Carry 87: move to R13-RECORDS-ONE-READER
READ: record_row.py:804 `failed_required` and 815 `not_green`, and the red rule in the loop of ci-watch.sh, judge by themselves; ci-watch.sh:337 asks `merge_train.classify` only for a deferred gate. That group's brief is "read in one place". If it does not take it: both ask `classify`. Control, as the carry says: H/r10_main_gate_replay.py with `--pending mutation typing closures` reads WAIT, without it only END.

### Carry 105: tests/harness_headers.py
(1) Half built, READ: `headroom_s` scales with the runner's own probe (cap 1.9), the reference the carry asked for. Left: a planted doubling passes, since the grade is 240 s against about 97 s of work on the CI runner (the file's own comment: 2.48 times). Fix: record the cost beside the bound and grade against it. Test: `headroom_verdict(2 * 96.8, 480, {})` must be (True, False); null, `headroom_verdict(96.8, 480, {})` is (True, True).
(2) READ 1126: `(base / ".git").exists()` is right for a linked worktree, whose .git is a file; the self-checks (1445, 1447) plant a folder only. Add one arm with `.git` as a file; the mutant `.is_dir()` must go red. Print one line when the strict checks are skipped.

### Carries 104, 106, 107: leave to that branch
104 (#4623): the sync, overlays and stale-log arms of agy_compact_done.sh with a null are there. 106 (#4560): OPEN-WITH-DETECTOR in fold_ledger.py with its planted case. 107 (#4633): NO-CONTROL refuses a detector without a self-test word, so the emptied detector of the carry is refused; still open: nothing runs the two detectors' self-tests, and one that keeps the word and is emptied would pass. Add them to the self-test runner after the merge, then close the three issues.

### Carry 109 (#4735)
- #4599, READ: decision 0013, lines 208 to 212 and 231 to 233, still says the fix review blocks an unanswered red of a check that is not required; fix-review.md blocks an unanswered OWED red only. The policy stand-in branch edits 0013 and keeps both sentences. Owner: R13-POLICY-standin; if it merges without them, two sentences here, with the owner's review.
- #4602, READ: all 18 decisions have a status line in their first three lines, in six spellings; nothing checks them. The check is small: the first word is one of accepted, recorded, superseded, revoked. Green today; a planted decision without the line is its red case.
- #4575, READ: agreement.mjs's header states that a differently spelled grammar is not found by discovery and that the pairs arm exists for it. Recommended: refuse as a stated limit.
- Replay parts: R13-REPLAY-HOME rewrites those files; move them there.
- Nine ids without a text: section 8.

### Carry 110 (#4737)
#4639 is left. The roster reading of brief_lint.mjs is being built on the checks branch (#5509). Two further items of this carry were not measured again. Ten ids without a text: section 8.

### Carries 81, 82, 98, 99
- 81, recommended: refuse. READ merge_train.py:3561 `outside_is_mains` fetches main and stops the train unless each file of OUTSIDE_MAIN_COPIES (1617) is byte-equal to main's. It fails closed and names the cure, train.sh freshens its checkout at every start, and the carry names no case. Record the refusal in the body.
- 82, READ: H/r10_tick_drivers.py:43 `import jsonschema`; no requirements file names it. It measures round 10's own replies. Mark it in its first docstring line as a record that is not run again; do not pin a package for it.
- 98, READ: r10_heat_meter.py:105 takes `Coord._learn_measured_cop`, which no file of the package has; r10_dead_rate_limit.py:65 takes HOUSE_LOSS_ALPHA from the coordinator module, it lives in fabric_learning.py:77; r11_no_indoor_learners.py:168 assigns `_current_action`, a view without a setter (coordinator.py:2720). Only round 11's lists cite them. Repair the second (one import); mark the other two as records, as in 82.
- 99: D14-s1-83 is half built. READ r10_rca_flush_dispatch.py:54 keys on the step "Report whether the slice reached main" (nightly.yml:617); r12_d14_gh_inputs.py:761 still takes the job's conclusion. Read the same step there. Test: a job that fails while that step succeeds counts as landed. D13-s2-04, the second half of D13-s3-01 (dev/audit/rounds/round4/D11/dora_keys.py) and D14-s1-82 are CARRY: measure first.

## 5. Parts C and D

### Carries 94 to 97 and 112: forms the scorer misses
A is unchanged since the carries were read, so their readings hold. Tests for tests/arch_score.py, whose `_sites(cycle)` counts the hub writes of one cycle body:
```python
for label, line in (("a bound mutator", "put = self._opt_config.update; put(x=1)"),
                    ("object.__setattr__", 'object.__setattr__(self._opt_config, "x", 1)'),
                    ("an item of vars()", 'vars(self._opt_config)["x"] = 1'),
                    ("vars().update", "vars(self._opt_config).update(x=1)")):
    got = _sites(line)
    R.check(f"hub_solve_writes sees {label} on a hub", got==1, f"got {got}")
```
The two vars() lines should turn green with the measures branch (#4677); the other two are this group's.
- 95, READ: common.py:538 to 542 indexes a target only when it is a plain name. Fix: every `ast.Name` with a Store context inside the target. Test: `A, B = 1, 2` and `[C, (D, *E)] = f()` give A to E. Trap: readers of `tops` may expect a single value.
- 97, READ: counters.py:405 `flatten` knows the classes of coordinator.py only. Fix: resolve a base through the package's imports. Test: a package whose coordinator derives from a class in base.py gives 1; null, a base from outside the package stays.
- 94, rest: whether `dict[str, object]` counts as loose, or only `Any`, needs the owner's ruling; the computed import and getattr forms: record them as stated limits in ABOUT.md.
- Every change here can move the score of an unchanged package: run the score before and after on main and write both figures in the body.

### Carries 73 and 74: enumerators
73: stated limits of two enumerators, named in their docstrings. Recommended: record them as such.
74: (a) pkg_types.py:196 `_anno` does not resolve `module.Class` (78 annotations, CARRY). Fix: follow the module's import and look the class up there. Test: two modules, `def f(x: b.B)` reads B; null, `b.Nope` stays unknown. (b) p7_dst_compare.py: the docstring (25) says untyped values print as UNTYPED; the calls min, max, sorted and sort skip them in silence (50, CARRY). Test: `sorted(rows)` of an unknown type prints one UNTYPED line. (c) n_registry_leak.py has no rule for `+=`, item store, `.update`, setattr and a lambda default: one planted case each, after R13-SEAM-LIFECYCLE.
Trap: P7 (31) and N-registry-leak (1) read pkg_types and can rise: read each new seam and re-record in the same pull request.

### Carry 108 (#4734): three copies of a rule in the product
READ at main; the same on every branch in flight that was looked at:
- zone_solver.py:421 `capped` inside stored_heat_kwh beside optimizer.py:2083 `_capped_value`. One owner in the lower module, imported by the other.
- coordinator.py:2964 builds the entry reader in line, beside `_live_reader` (1917), the owner.
- sysid.py:290 `p.buffer_tank_heat_loss_coefficient * (driver - p.buffer_room_temp)` beside valve_store.py:43 `buffer_loss_kw`, the owner.
Recommended: give them to the groups that hold the files. Test for each: replace the owner's function by one that doubles the value and see the user follow; for sysid that fails today because the module holds no such name.

### Carry 111 (#4738)
READ: bugclasses.json has no entry N12-detector-blind-spot. Fix: fold it into N-structure-blind (the same mechanism, a detector that reads a stand-in) through that entry's `aliases`, and say so when closing. D9-s3-05 stays open: a floor with less noise than the leak; three branches edit tests/cycle_lane.py.

## 6. Part E: class closings
Rule (ADR-R12-029): the members have merged, and the enumerator reads 0 or its count is held with a cited reason; without an enumerator, the member fixes and a cited sweep.
| class | open issues | enumerator at main |
|---|---|---|
| I1 | #4731 #5350 | none |
| I3 | #4737 #5084 | none |
| I4 | #4735 #5146 | agreement.mjs, no count |
| I5 | #4730 #5384 #5755 | none; waits for the text groups |
| N-comment-style | #4739 #5764 | none; waits for the text groups |
| N-move-stale-path | #4759 #5416 | none |
| N-structure-blind | #4733 #5214 | tests/structure.py, no count |
| N12-detector-blind-spot | #4738 | no class entry (carry 111) |
| N-silent-zero | #5201 | 52, recorded 52 (RUN) |
| N-instrument-locator | #5311 | 0, recorded 0 (RUN), while round 13 found cases: it does not see them |
| P6, P8, N-duplicated-rule | #5334, #4753, #4734 | none |

Traps: 26 of the 40 issues the group lists are closed already. The ten roll-ups its brief names (#4759 #4739 #4738 #4737 #4735 #4733 #4731 #4730 #4753 #4734) are not on its `issues` list, and its `fixes` list is empty; pr-contract.yml derives from these two lists which issues a body may close. The lead fills them before the pull request opens.

Carry 76, N-uncleared-issue, 10 seams (RUN), unread one by one: `$issue_id` (issues.py:94, setpoint_check.py:83), accuracy_drift (coordinator.py:6738), cop_degradation (6579), dhw_disinfection_switch_lost (legionella.py:647), dhw_legionella_unreachable (legionella_notices.py:187), dhw_legionella_unverified (:239), freq_watchdog (coordinator.py:7712, its clearing is gated after a restart), solve_failures (:555), solve_worker_fallback (:1599), store_version (store.py:479, no clearing at all). Read freq_watchdog and store_version first.
Carry 77, N-solve-recompute: 28 at main (RUN), recorded 29. By name only, bodies unread: a person's act 15 (boost 2, buttons 3, mode, parameters, manual plan 2, learned snapshot, away, heat-loss refit, heat-loss reset, optimise now 2); the cycle and its wiring 10 (entry setup, `_await_optimize` 2, `__init__` 3, `_pipeline`, `async_apply_held`, `async_request_refresh`, `publish_then_refresh`); what-if 2; the solar source's own refresh 1. Needs one sentence per site in the body, then the count is held.
Carry 78: #3783 is done. #3749 counts 1 (RUN): pump_mode.py:384 `write_mode`, whose domain the reader cannot tell; read again after the write door. #3774 is recorded at 14 and was closed although the body of #4923 says it stays open: it needs a reading or a reopening.
Carry 80: all 15 issues are open. With an enumerator, recorded counts: P2 #3744 33, P1 #3757 70, N-stale-step-actuation #3764 26, N-swallowed-failure #3784 53, N-restore-race #4751 17, P7 #4767 31. Without: #3748 #3762 #4740 #4746 #4749 #4750 #4755 #4761 #4772; these close on their members and a sweep cited in the body. They are product classes: read them after the product branches.

## 7. No code here
- 64 (P883), 67 (P888), 68 (P890): deferred to R13-LOOPS-end, whose branch does not touch cloud_relay.sh. 66 (P887): to R13-ROSTER-derived-done. 69 (P891): to R13-PLAN-one-date. 70 (P896): after P884, in R13-OWNER-CI-TIME. 71 (P898): deferred without a group. 65 (P886): logged, nothing to build. The roster calls 64 and 65 "Accepted"; dev/programme/triage/r12-roundend.md says DEFER and LOG.
- P885 in the same file is ACCEPTED to this group (run the register check before the restore step of governance.yml) and is not among its open carries.
- 100 (#3313) and 102 (#3656): their records refuse a further countermeasure and propose the close. Needed: one ruling that a recorded refusal closes as not planned.
- 101 (#3369): the reading is due from 2 January: `node tools/policy/policy_lint.mjs --stats --since 4fe49cec1b` with a GitHub token. RUN without one: 113 merges in the window, no histogram. Below three closes it.
- 103 (#3961): the shadow's reading was due 1 January; the repair belongs to R12-OWNER-MERGE-METHODS.
- 72, READ: round4/D6/claims.py `_hc_default` unwraps the suggested value, so C69 to C71 read the default itself; run claims.py once and tag it. Item 2 is a note about a merged head: nothing to build.
- 79, READ: H/r12_outside_why_now.py has the run "hot water" (lines 82 and 111). The roster's "no hot-water run was found" is wrong; tag it built.

## 8. No text on origin
Carries 48 to 63 are lines 15, 26, 69, 79, 87, 100, 130, 209, 212, 214 to 219 and 224 of a file that is on none of main, plan and roster. Ids without a text: D14-s1-03 (75); D15-s2-01, -02, -05, -06, -07, D15-s3-02, -03, D17-s1-01, D8-s2-01 (109); D11-s1-01, -02, -05, -06, D11-s2-01, -02, -03, D11-s3-01, -02, D5-s10-02 (110).
