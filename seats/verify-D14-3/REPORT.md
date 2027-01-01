# verify-D14-3

Ten findings of D14-s2, each run through the three lenses at the finder's tree. My harnesses are beside this file; `v1_runs.sh` re-runs the finders'.

## D14-s2-01: verify, low

The class ratchet holds 13 seams of slack over 7 classes, so new P1 and P7 seams pass the gate

- **value**: 4 further P1 seams and 1 further P7 seam accepted; 13 seams of slack over 7 classes
- **metric definition**: new seams of a class, appended one line or function at a time to a production module, that the unmodified tests/class_ratchet.py accepts before it first refuses
- **method**: v2_01_slack.sh: copy of HEAD, seams appended to custom_components/heatpump_optimizer/tariff.py, gate script run per class at 0, 1, 2 (P7) and 0, 1, 4, 5 (P1) plants
- **attacks**: Null (no plant) rc 0. The fifth P1 plant is refused (71 above 70), so the barrier works once the slack is spent and the slack is exactly the room. Single-line production mutation the class gate misses: `def f(a: datetime, b: datetime) -> bool: return a < b` in tariff.py (P7 reads 31 at 31). Only the class ratchet was run on the plants, not the whole suite. By design in part: the script's docstring says a drop passes and asks for a re-record, so this is a cost of a stated rule, not a broken check. tests/run.sh does run it on the gate. Nothing in a house changes. D14-s2-74 lists the same 13 seams as a side remark.
- **reproduced**: 13 seams over 7 classes; planted_accepted 2 of 2; perturbed (tight record) 0 of 2; null base_rc 0; load1 6.30. Leave-one-out: without P1 9, without N-order-coupling 10; no one class carries it
- **independent value**: P1 66 to 70 of 70 accepted, 71 refused; P7 30 to 31 of 31 accepted; load1 13.53 (a count)
- **reachable**: Developer only: any pull request adding a seam in one of the 7 classes. No household path
- **class**: No class fits well; nearest N-structure-blind (a ratchet with room a new member passes through)
- **seam rule enumerates**: yes: reads all 27 ratcheted classes and prints the slack of each

## D14-s2-02: verify, low

The live-head cancel detector counts the merge train's own recorded pause as an outside cancel

- **value**: 1 of 1 pause cancel counted; the detector reads no pause record (0 mentions)
- **metric definition**: verdict of livehead_cancels.in_class for a live-head cancel, by the credential that sent it; and class events in the snapshot that a pause spaced 5 minutes apart could have made
- **method**: v2_02_73_attribution.py: in_class over credential x live/superseded, a scan of the detector's source for the pause record, and the pause's own pacing rule applied to the committed snapshot
- **attacks**: The harness assigns the operator login itself, so 1 of 1 follows from the login rule; the substance is that ci_pause.py posts with the operator's credential at a live head, and nothing in the detector knows it. One clause is too strong: that none of the 25 can be cleared of the pause. The pause takes one pull request per pass, 5 minutes apart, so at most 13 of the 19 cancel events can be its work (assuming one train) and at least 6 are not. The ledger's detector_idea already names the pause (P267) as a countermeasure. Same detector as D14-s2-73, whose 25 this finding qualifies; not the same fault.
- **reproduced**: misread_as_class 1 of 1; null (bot canceller) 0; perturbed (pause record subtracted) 0
- **independent value**: operator at a live head: counted; superseded, bot and concurrency: not counted; 13 of 19 events at most could be the pause
- **reachable**: Developer only: ci_priority.json sets the pause at 5 min queued, 5 min apart, and the merge train drives it. Whether it fired in the window is not in the tree
- **class**: N-livehead-operator-cancel (its instrument)
- **seam rule enumerates**: yes: the grep names cancel_superseded.py, ci_pause.py and ci_probe.py, plus merge_train.py, whose match is a self-test row

## D14-s2-03: verify, low

The N-step-grid barrier skips card inputs: an off-grid slider minimum passes every gate arm

- **value**: 3 of 3 off-grid minimums pass the card tests, the ratchet and the browser test
- **metric definition**: single-line edits of a slider's minimum in the production card that tests/card.mjs, n_step_grid.py --no-card (the ratcheted form) and tests/card_browser.mjs all accept
- **method**: v2_03_sliders.sh: a copy of HEAD per edit, other minimums than the finder's, the hot-water slider added, and the browser test run as a fourth arm
- **attacks**: Single-line production mutations in www/heatpump-optimizer-card.js: wi-temp min 16 to 16.25, wi-quiet-frac min 0.6 to 0.615, wi-dhw-min to DHW_MIN_FLOOR + 0.03. All three pass all three gate forms, and the browser test, which the finder did not run, does not save it. Null: the unedited copy passes everywhere. The check does catch a step edit (the finder's two step arms, card.mjs rc 1), so the gap is the minimum only. The hot-water edit also reads 0 in the full enumerator, so the finder's perturbation (judge with the card arm) would not close the gap for that slider; why it reads 0 was not established. The whole suite was not run on the edits. Today's tree reads 0 seams, so no household meets this; if it came, a slider would show a stored value a fraction of a step off.
- **reproduced**: flagged_by_full 4, missed_by_gate 2 of 4, perturbed_missed 0; null 0 and card.mjs rc 0; load1 5.16 at the end
- **independent value**: 3 of 3 minimum edits accepted by the gate forms; the full enumerator flags 2 of them
- **reachable**: The sliders are in the shipped card, but the defect needs a future edit
- **class**: N-step-grid
- **seam rule enumerates**: partly: it reads 0 on the live tree and flags two sliders' planted minimums, but not the hot-water slider's

## D14-s2-04: verify, low

Three classes record a detector command that exits without a reading when run as recorded

- **value**: 3 classes as claimed, and a fourth (P9)
- **metric definition**: classes whose recorded detector command, run as written from the root of a clean copy, exits on a missing input without a reading
- **method**: v2_04_detectors.py: every distinct command recorded as a detector (50 over 53 classes), run in a copy of HEAD, 75 s each; each failure then read against the ledger's full text
- **attacks**: The raw run prints 9 dead classes, but most come from my pattern cutting a command's own arguments off (I1, I2, P5 and others); read in full, those entries name their arguments. What remains is I4 (refused=7), the two selftest_scope classes (rc 2, usage) and P9: `node tests/card_browser.mjs` exits 1 asking for tests/plan_view.py first. Commands still running at 75 s were not judged. In mitigation I4 and P9 name the job that runs them and that job passes the inputs, so the gate is unaffected; only a seat re-running the ledger by hand is stopped.
- **reproduced**: dead_commands 3 of 3; null (N-restore-race) 0; perturbed (I4 given --py-json) 2
- **independent value**: 4 classes: I4, R10-SELFTEST-TABLE-SHRINK, R11-SELFTEST-TABLE-ADDITIONS, P9
- **reachable**: Developer only: an audit seat following the ledger
- **class**: I5
- **seam rule enumerates**: the jq lists every recorded command, but the harness runs only the three it names, so it missed P9

## D14-s2-05: verify, low

The P6 barrier judges payload reads in eleven named modules only; a new consumer module passes

- **value**: the read planted in notifier.py is accepted; the same read in sensor.py is refused
- **metric definition**: whether the P6 K check of the unmodified tests/entities.py refuses a one-line read of a payload key nobody produces, by the production file it is added to
- **method**: v2_05_p6.sh: a copy of HEAD with one line added to an existing production module, then the real tests/entities.py; v2_05_typing.sh: the same line under mypy --strict
- **attacks**: The finder lifts the arm out of the suite and plants a new file, which the arm cannot see by construction; the whole suite with an existing module shows the same gap. Single-line production mutation: `_ = data.get("zz_never_produced")` in notifier.py's handle. The P6 K line stays ok, while in sensor.py it reads '1 of 70 reads have no producer'. Typing does not close it: mypy --strict accepts a get of an unknown key on the Payload TypedDict. Only entities.py and mypy were run on the plant; a behaviour test could still catch a real misread key. Neither live read lacks a producer today, so no house is affected. The ledger's barrier text claims coverage of every read its universes reach, which leaves this gap unnamed.
- **reproduced**: planted_accepted 1 of 1; null (sensor.py) 0; perturbed (every module judged) 0; judged_reads 69, unjudged_reads 2, unproduced_unjudged 0
- **independent value**: notifier.py: P6 K ok; sensor.py: P6 K FAIL, 1 of 70; mypy errors 0 before and 0 after
- **reachable**: notifier.py and plan_rows.py read the payload in real Home Assistant, but a wrong key is a future edit, not a present one
- **class**: P6
- **seam rule enumerates**: yes for the live tree: it lists every module outside the named set and both unjudged reads

## D14-s2-71: weaken, low

solve_gate._GATES WeakKeyDictionary retains torn-down coordinators via gate.extras after async_shutdown

- **value**: 0 of 22 shutdown points in the automatic cycle; 3 of 11 and 4 of 8 in Optimize Now under a fixed mode
- **metric definition**: event-loop turns at which an async_shutdown, followed by the entry's on_unload callbacks, leaves the coordinator alive after two gc passes
- **method**: v2_71_shutdown_sweep.py: the real _async_update_data and async_optimize_now with a shutdown injected after every turn; only the input fetch, solver, executor and Store are stubbed, and each yields
- **attacks**: The harness calls _solve_tail by hand and shuts down before publish. In the automatic cycle that gap has no suspension point: what follows the write of extras is synchronous up to async_publish_solved, which clears them first. So 0 of 11, and 0 of 11 with a killed-solve pace to save (the stub's save is made to yield). The gap is real in one path: Optimize Now in comfort, boost or off solves first and then fetches. An unload inside that fetch keeps the coordinator, and if the fetch fails the extras stay until a later publish or solve, so any reload until then leaks. What the house does wrong: nothing. What is lost: about 0.17 MB per such reload in this rig, until Home Assistant restarts. What stops it today: the publish in every normal cycle. The claim that gate.unplanned also holds the coordinator is not borne out: that closure holds hass and the gate. Rig note: without the on_unload callbacks early_cutoff._STATES also held it; Home Assistant runs them, and then it does not. n_registry_leak.py already flags this seam and the ratchet carries it at 1.
- **reproduced**: torn_alive 5 of 5; null 0; perturbed 0; load1 2.56
- **independent value**: auto 0 of 11; auto with pace save 0 of 11; fixed-mode Optimize Now 3 of 11; the same with a failed fetch 4 of 8; all 0 with extras cleared at shutdown; 0.170 MB each
- **reachable**: Yes, narrowly: Optimize Now or run_optimization in a fixed mode, then a reload during the fetch or after a failed one. Not in the automatic cycle
- **class**: N-registry-leak
- **seam rule enumerates**: no: the harness probes one site. tools/audit/classes/n_registry_leak.py is the enumerator (46 weak registries, 1 seam)

## D14-s2-72: weaken, low

HeatPumpOptimizer._co_optimize leaks _dhw_requirement and _space_avail on rejected early return and exception

- **value**: 0 of 143 calls left a state different in value; 0 of 82 solves changed
- **metric definition**: _co_optimize calls that hand back the incumbent with a requirement or availability not value-equal to the one at entry, and solves whose captured plan differs once the entry state is restored
- **method**: v2_72_real_solves.py: every golden scenario (50) and 32 stress solves (legionella cycle due, PV surplus, four price and two weather profiles), each with a stale object solved again with the restore in place
- **attacks**: The harness replaces _dhw_build, the planner and solve_space with fakes and compares object identity. In real solves the early return does leave a new object (26 calls), but it was value-equal each time: the requirement comes from windows, floors and draws, which a re-plan does not move unless the legionella step or the coil's wood read moves. With a wood coil the published walk builds its own requirement afterwards. The exception branch ran 0 times; it is marked defensive. What the house does wrong: nothing measured. What stops it today: the equal value. The missing restore is a real trap for a later change, hence low and not refuted. A solve where the legionella step moves while the schedule stays within 1e-4 was looked for and not found, which is not proof there is none.
- **reproduced**: leaked_attrs 3 (1 early return, 2 exception); null 0; perturbed 0. Leave-one-out: without the exception case 1
- **independent value**: 143 calls, 135 incumbents, 26 stale objects, 0 stale values, 0 exceptions, 0 plans changed
- **reachable**: The early return is reached in real solves with no effect found; the exception branch was not reached
- **class**: N-order-coupling
- **seam rule enumerates**: no: the harness probes one function. tools/audit/classes/n_order_coupling.py is the enumerator; it reads 2 seams, both on the except path, and misses the early return

## D14-s2-73: weaken, low

25 live-head non-bot ci.yml cancellations lost 260.3 runner-minutes in the 43h window with no barrier

- **value**: 25 attempts in 19 events, 260.3 min; median 2.7 min
- **metric definition**: live-head attempts cancelled by a login other than the Actions bot in the committed snapshot; events are attempts on one branch within 60 s
- **method**: v2_02_73_attribution.py: own recount from the snapshot, grouped into events, with leave-one-out on the minutes
- **attacks**: The count holds. Both controls rewrite the field the count reads, so they show the filter works and nothing about cause. One attempt is 78.5 of the 260.3 minutes (181.8 without it), and 11 of 25 are label or edit runs worth 21.5 min together. All 25 carry one operator login, and the owner-ruled pause posts under it, so up to 13 of 19 events may be allowed cancels (D14-s2-02): 'no barrier' is then partly a count of sanctioned work. The ledger says on purpose that these are process incidents not counted in total, so total=0 is not an error. The cost is runner minutes, with no defect in the product: low by COMMON.md item 7. The snapshot was taken as given; GitHub was not read.
- **reproduced**: class_count 25, 260.3 min, unattributed_live 2; --null-head 0; --perturb 0; self-test planted=1 null=0
- **independent value**: 25 attempts, 19 events, 14 branches, 260.3 min; 181.8 min without the largest; at least 6 events the pause cannot have made
- **reachable**: Developer only: continuous integration on pull requests
- **class**: N-livehead-operator-cancel
- **seam rule enumerates**: only within its frozen snapshot; a new window needs livehead_cancels.py --fetch

## D14-s2-74: weaken, low

bugclasses.json drifts from class_ratchet.json across 8 non-refused entries with no cross-check

- **value**: 2 wrong entries; the other 6 are counts dated to an earlier commit
- **metric definition**: ratcheted classes whose ledger status contradicts the ratchet, apart from those whose ledger count differs from the ratchet's but is stated at a named commit
- **method**: own comparison of bugclasses.json and class_ratchet.json over every ratcheted class, reading each ledger count with the commit it is stated at
- **attacks**: The two open entries are real drift: N-objective-as-money and N-orphan-doc are ratcheted at 0 with their controls on the gate, while the ledger says open with no detector and no barrier. The six 'stale' counts all read 'N seam(s) at <commit>'; they record a past reading and do not claim today's. No rule in the tree asks the two files to agree, so the property is the finder's proposal. By the finder's own measure the list is also short: P7's barrier text says 23 at 96384820e3 against 31. N-instrument-locator is open and ratcheted too; the finder leaves it out as refused. No check compares the files: fold_ledger.py does not name class_ratchet.json.
- **reproduced**: drift 8 (2 open_but_ratcheted, 6 stale_count); perturbed 0. No null is given: the record has none and the perturbation rewrites the ledger from the ratchet. Leave-one-out: any one entry out leaves 7
- **independent value**: 2 contradictions; 7 dated counts that differ (the 6 claimed and P7); 0 undated counts that differ
- **reachable**: Developer only: an audit seat reading the ledger
- **class**: I5
- **seam rule enumerates**: no: it misses P7

## D14-s2-75: weaken, low

p2_fact_twice.py PLANTS has 3 of 5 stale anchors (--control crashes) and ratchet.py TIMEOUT_S=900 cuts P2 self-test

- **value**: 3 of 5 anchors stale; the P2 self-test passes (rc 0)
- **metric definition**: PLANTS anchors absent from their named file; and the exit code of tests/class_ratchet.py --self-test P2, the nightly's command, in a clean copy
- **method**: ran p2_fact_twice.py --control directly, and v2_75_p2.sh: the nightly's self-test for P2 with its time and load
- **attacks**: The anchor half holds: --control stops on an AssertionError before judging a site. The timeout half does not: the limit is per child process, and the whole self-test finished rc 0, failed=0 in 912 s on a box at load1 5 to 14. That is an outcome, not a timing comparison, though the margin under load is thin. No workflow or test runs --control; the gate uses --controls, whose families are anchored separately and pass. The two void families' lost anchors are stated in the source beside VOID_FAMILIES. So what is broken is a hand-run check of the detector's recall: low. The harness is in s2-twin-more; the path in the finding's commands does not exist.
- **reproduced**: stale_plants 3 of 5, control_rc 1, ratchet_timeout_s 900; null 0; perturbed 0 (from s2-twin-more). Leave-one-out: 2 remain, and --control still fails
- **independent value**: --control rc 1 at thermal_model.py's two-zone anchor; --self-test P2 rc 0 in 912 s, load1 4.99 at the end, 14.18 at its highest reading; thread_factor not taken, threads pinned to 1
- **reachable**: Developer only, and only by hand
- **class**: N-move-stale-path
- **seam rule enumerates**: yes for PLANTS; it only counts the void families and does not test their anchors
