"""Writes REPORT.json and REPORT.md from the votes below. Run: python3 $HOME/verify-D14-3/build_report.py"""
import json, os
from pathlib import Path
D = Path(os.environ["HOME"]) / "verify-D14-3"
F = {x["id"]: x for x in json.load(open(Path(os.environ["HOME"]) / "FINDINGS.json"))}
K = ("vote", "severity", "value", "metric_definition", "method", "attacks", "reproduced", "independent_value", "reachable", "class", "seam_rule_enumerates")
V = {}
def v(i, *a): V[i] = dict(zip(K, a, strict=True))
v("D14-s2-01", "verify", "low", "4 further P1 seams and 1 further P7 seam accepted; 13 seams of slack over 7 classes",
  "new seams of a class, appended one line or function at a time to a production module, that the unmodified tests/class_ratchet.py accepts before it first refuses",
  "v2_01_slack.sh: copy of HEAD, seams appended to custom_components/heatpump_optimizer/tariff.py, gate script run per class at 0, 1, 2 (P7) and 0, 1, 4, 5 (P1) plants",
  "Null (no plant) rc 0. The fifth P1 plant is refused (71 above 70), so the barrier works once the slack is spent and the slack is exactly the room. Single-line production mutation the class gate misses: `def f(a: datetime, b: datetime) -> bool: return a < b` in tariff.py (P7 reads 31 at 31). Only the class ratchet was run on the plants, not the whole suite. By design in part: the script's docstring says a drop passes and asks for a re-record, so this is a cost of a stated rule, not a broken check. tests/run.sh does run it on the gate. Nothing in a house changes. D14-s2-74 lists the same 13 seams as a side remark.",
  "13 seams over 7 classes; planted_accepted 2 of 2; perturbed (tight record) 0 of 2; null base_rc 0; load1 6.30. Leave-one-out: without P1 9, without N-order-coupling 10; no one class carries it",
  "P1 66 to 70 of 70 accepted, 71 refused; P7 30 to 31 of 31 accepted; load1 13.53 (a count)",
  "Developer only: any pull request adding a seam in one of the 7 classes. No household path",
  "No class fits well; nearest N-structure-blind (a ratchet with room a new member passes through)", "yes: reads all 27 ratcheted classes and prints the slack of each")
v("D14-s2-02", "verify", "low", "1 of 1 pause cancel counted; the detector reads no pause record (0 mentions)",
  "verdict of livehead_cancels.in_class for a live-head cancel, by the credential that sent it; and class events in the snapshot that a pause spaced 5 minutes apart could have made",
  "v2_02_73_attribution.py: in_class over credential x live/superseded, a scan of the detector's source for the pause record, and the pause's own pacing rule applied to the committed snapshot",
  "The harness assigns the operator login itself, so 1 of 1 follows from the login rule; the substance is that ci_pause.py posts with the operator's credential at a live head, and nothing in the detector knows it. One clause is too strong: that none of the 25 can be cleared of the pause. The pause takes one pull request per pass, 5 minutes apart, so at most 13 of the 19 cancel events can be its work (assuming one train) and at least 6 are not. The ledger's detector_idea already names the pause (P267) as a countermeasure. Same detector as D14-s2-73, whose 25 this finding qualifies; not the same fault.",
  "misread_as_class 1 of 1; null (bot canceller) 0; perturbed (pause record subtracted) 0",
  "operator at a live head: counted; superseded, bot and concurrency: not counted; 13 of 19 events at most could be the pause",
  "Developer only: ci_priority.json sets the pause at 5 min queued, 5 min apart, and the merge train drives it. Whether it fired in the window is not in the tree",
  "N-livehead-operator-cancel (its instrument)", "yes: the grep names cancel_superseded.py, ci_pause.py and ci_probe.py, plus merge_train.py, whose match is a self-test row")
v("D14-s2-04", "verify", "low", "3 classes as claimed, and a fourth (P9)",
  "classes whose recorded detector command, run as written from the root of a clean copy, exits on a missing input without a reading",
  "v2_04_detectors.py: every distinct command recorded as a detector (50 over 53 classes), run in a copy of HEAD, 75 s each; each failure then read against the ledger's full text",
  "The raw run prints 9 dead classes, but most come from my pattern cutting a command's own arguments off (I1, I2, P5 and others); read in full, those entries name their arguments. What remains is I4 (refused=7), the two selftest_scope classes (rc 2, usage) and P9: `node tests/card_browser.mjs` exits 1 asking for tests/plan_view.py first. Commands still running at 75 s were not judged. In mitigation I4 and P9 name the job that runs them and that job passes the inputs, so the gate is unaffected; only a seat re-running the ledger by hand is stopped.",
  "dead_commands 3 of 3; null (N-restore-race) 0; perturbed (I4 given --py-json) 2",
  "4 classes: I4, R10-SELFTEST-TABLE-SHRINK, R11-SELFTEST-TABLE-ADDITIONS, P9",
  "Developer only: an audit seat following the ledger", "I5", "the jq lists every recorded command, but the harness runs only the three it names, so it missed P9")
v("D14-s2-71", "weaken", "low", "0 of 22 shutdown points in the automatic cycle; 3 of 11 and 4 of 8 in Optimize Now under a fixed mode",
  "event-loop turns at which an async_shutdown, followed by the entry's on_unload callbacks, leaves the coordinator alive after two gc passes",
  "v2_71_shutdown_sweep.py: the real _async_update_data and async_optimize_now with a shutdown injected after every turn; only the input fetch, solver, executor and Store are stubbed, and each yields",
  "The harness calls _solve_tail by hand and shuts down before publish. In the automatic cycle that gap has no suspension point: what follows the write of extras is synchronous up to async_publish_solved, which clears them first. So 0 of 11, and 0 of 11 with a killed-solve pace to save (the stub's save is made to yield). The gap is real in one path: Optimize Now in comfort, boost or off solves first and then fetches. An unload inside that fetch keeps the coordinator, and if the fetch fails the extras stay until a later publish or solve, so any reload until then leaks. What the house does wrong: nothing. What is lost: about 0.17 MB per such reload in this rig, until Home Assistant restarts. What stops it today: the publish in every normal cycle. The claim that gate.unplanned also holds the coordinator is not borne out: that closure holds hass and the gate. Rig note: without the on_unload callbacks early_cutoff._STATES also held it; Home Assistant runs them, and then it does not. n_registry_leak.py already flags this seam and the ratchet carries it at 1.",
  "torn_alive 5 of 5; null 0; perturbed 0; load1 2.56",
  "auto 0 of 11; auto with pace save 0 of 11; fixed-mode Optimize Now 3 of 11; the same with a failed fetch 4 of 8; all 0 with extras cleared at shutdown; 0.170 MB each",
  "Yes, narrowly: Optimize Now or run_optimization in a fixed mode, then a reload during the fetch or after a failed one. Not in the automatic cycle",
  "N-registry-leak", "no: the harness probes one site. tools/audit/classes/n_registry_leak.py is the enumerator (46 weak registries, 1 seam)")
v("D14-s2-72", "weaken", "low", "0 of 143 calls left a state different in value; 0 of 82 solves changed",
  "_co_optimize calls that hand back the incumbent with a requirement or availability not value-equal to the one at entry, and solves whose captured plan differs once the entry state is restored",
  "v2_72_real_solves.py: every golden scenario (50) and 32 stress solves (legionella cycle due, PV surplus, four price and two weather profiles), each with a stale object solved again with the restore in place",
  "The harness replaces _dhw_build, the planner and solve_space with fakes and compares object identity. In real solves the early return does leave a new object (26 calls), but it was value-equal each time: the requirement comes from windows, floors and draws, which a re-plan does not move unless the legionella step or the coil's wood read moves. With a wood coil the published walk builds its own requirement afterwards. The exception branch ran 0 times; it is marked defensive. What the house does wrong: nothing measured. What stops it today: the equal value. The missing restore is a real trap for a later change, hence low and not refuted. A solve where the legionella step moves while the schedule stays within 1e-4 was looked for and not found, which is not proof there is none.",
  "leaked_attrs 3 (1 early return, 2 exception); null 0; perturbed 0. Leave-one-out: without the exception case 1",
  "143 calls, 135 incumbents, 26 stale objects, 0 stale values, 0 exceptions, 0 plans changed",
  "The early return is reached in real solves with no effect found; the exception branch was not reached", "N-order-coupling",
  "no: the harness probes one function. tools/audit/classes/n_order_coupling.py is the enumerator; it reads 2 seams, both on the except path, and misses the early return")
v("D14-s2-73", "weaken", "low", "25 attempts in 19 events, 260.3 min; median 2.7 min",
  "live-head attempts cancelled by a login other than the Actions bot in the committed snapshot; events are attempts on one branch within 60 s",
  "v2_02_73_attribution.py: own recount from the snapshot, grouped into events, with leave-one-out on the minutes",
  "The count holds. Both controls rewrite the field the count reads, so they show the filter works and nothing about cause. One attempt is 78.5 of the 260.3 minutes (181.8 without it), and 11 of 25 are label or edit runs worth 21.5 min together. All 25 carry one operator login, and the owner-ruled pause posts under it, so up to 13 of 19 events may be allowed cancels (D14-s2-02): 'no barrier' is then partly a count of sanctioned work. The ledger says on purpose that these are process incidents not counted in total, so total=0 is not an error. The cost is runner minutes, with no defect in the product: low by COMMON.md item 7. The snapshot was taken as given; GitHub was not read.",
  "class_count 25, 260.3 min, unattributed_live 2; --null-head 0; --perturb 0; self-test planted=1 null=0",
  "25 attempts, 19 events, 14 branches, 260.3 min; 181.8 min without the largest; at least 6 events the pause cannot have made",
  "Developer only: continuous integration on pull requests", "N-livehead-operator-cancel", "only within its frozen snapshot; a new window needs livehead_cancels.py --fetch")
v("D14-s2-74", "weaken", "low", "2 wrong entries; the other 6 are counts dated to an earlier commit",
  "ratcheted classes whose ledger status contradicts the ratchet, apart from those whose ledger count differs from the ratchet's but is stated at a named commit",
  "own comparison of bugclasses.json and class_ratchet.json over every ratcheted class, reading each ledger count with the commit it is stated at",
  "The two open entries are real drift: N-objective-as-money and N-orphan-doc are ratcheted at 0 with their controls on the gate, while the ledger says open with no detector and no barrier. The six 'stale' counts all read 'N seam(s) at <commit>'; they record a past reading and do not claim today's. No rule in the tree asks the two files to agree, so the property is the finder's proposal. By the finder's own measure the list is also short: P7's barrier text says 23 at 96384820e3 against 31. N-instrument-locator is open and ratcheted too; the finder leaves it out as refused. No check compares the files: fold_ledger.py does not name class_ratchet.json.",
  "drift 8 (2 open_but_ratcheted, 6 stale_count); perturbed 0. No null is given: the record has none and the perturbation rewrites the ledger from the ratchet. Leave-one-out: any one entry out leaves 7",
  "2 contradictions; 7 dated counts that differ (the 6 claimed and P7); 0 undated counts that differ",
  "Developer only: an audit seat reading the ledger", "I5", "no: it misses P7")
v("D14-s2-75", "weaken", "low", "3 of 5 anchors stale; the P2 self-test passes (rc 0)",
  "PLANTS anchors absent from their named file; and the exit code of tests/class_ratchet.py --self-test P2, the nightly's command, in a clean copy",
  "ran p2_fact_twice.py --control directly, and v2_75_p2.sh: the nightly's self-test for P2 with its time and load",
  "The anchor half holds: --control stops on an AssertionError before judging a site. The timeout half does not: the limit is per child process, and the whole self-test finished rc 0, failed=0 in 912 s on a box at load1 5 to 14. That is an outcome, not a timing comparison, though the margin under load is thin. No workflow or test runs --control; the gate uses --controls, whose families are anchored separately and pass. The two void families' lost anchors are stated in the source beside VOID_FAMILIES. So what is broken is a hand-run check of the detector's recall: low. The harness is in s2-twin-more; the path in the finding's commands does not exist.",
  "stale_plants 3 of 5, control_rc 1, ratchet_timeout_s 900; null 0; perturbed 0 (from s2-twin-more). Leave-one-out: 2 remain, and --control still fails",
  "--control rc 1 at thermal_model.py's two-zone anchor; --self-test P2 rc 0 in 912 s, load1 4.99 at the end, 14.18 at its highest reading; thread_factor not taken, threads pinned to 1",
  "Developer only, and only by hand", "N-move-stale-path", "yes for PLANTS; it only counts the void families and does not test their anchors")
exec((D / "votes_late.py").read_text()) if (D / "votes_late.py").exists() else None
assert all(all(str(x).strip() for x in r.values()) for r in V.values())
json.dump({"unit": "verify-D14-3", "votes": [{"id": i, **V[i]} for i in F if i in V]}, open(D / "REPORT.json", "w"), indent=1)
L = ["# verify-D14-3", "", "Ten findings of D14-s2, each run through the three lenses at the finder's tree. My harnesses are beside this file; `v1_runs.sh` re-runs the finders'.", ""]
for i in F:
    if i not in V: L += [f"## {i}", "", "not voted yet", ""]; continue
    r = V[i]; L += [f"## {i}: {r['vote']}, {r['severity']}", "", F[i]["title"], ""] + [f"- **{k.replace('_', ' ')}**: {r[k]}" for k in K[2:]] + [""]
(D / "REPORT.md").write_text("\n".join(L)); print(len(V), "votes", [i for i in F if i not in V], "open")
