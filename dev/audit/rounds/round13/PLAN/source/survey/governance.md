# Tests, tools, CI and policy: 101 findings, 32 mechanisms, read at 080843615d9

91 keep, 8 merge, 2 done, 0 refuse. No household meets any of them. Proposed: **five new groups (A to E)**, the rest into open groups or settled by a sentence.
Done: D11-s4-01 (#5040 deleted the tool), D11-s5-07 (#5038, arm 15 of `train.sh`'s self-test).
Sizes are mine, from reading; no cost was measured. **[G]** = the check passes on a fault; these come first.

## A. R13-CHECKS-say-red, M, first. A check that did nothing, or lost its verdict, is not green
| mech | findings | owner file | change | closes the class? | size |
|---|---|---|---|---|---|
| no-work-no-green **[G]** | D11-s7-01, D11-s3-06, D11-s7-03 | `.github/workflows/nightly.yml`, `tests/entities.py` | One bash default with pipefail for every workflow, and `record` refuses a night whose gate printed no decision. `mutation_table.py` ends non-zero on a timed-out baseline; one table pins each required job to the command it must run. | pipe losses yes, by the default plus one check; emptied jobs yes for required ones | S |
| exit-status-driven **[G]** | D11-s1-03, D11-s6-01, D11-s5-01 | `tools/policy/policy_lint_mutants.mjs` (`entryExitControl`, 239) | One driver over a table {program, red input, green input} asserts the process status. Rows first for the required checks (`prelude.py`, `codescan_wait.py`), `coverage_ratchet.py`, `agreement`, `rules_sync`, `fragments_sync`, `field_coverage`, `review_packet.py`. | yes, if the self-test wiring refuses a program with an exit and no row | M |
| selftest-one-runner **[G]** | D11-s3-03, D11-s1-02 | `tools/ci/selftest_step.sh`, `tools/audit/seat/selftest_wiring.py` | The shell every step already runs through refuses a self-test that printed no tally, in place of a grep per step. The wiring check also reads `tests/` and the spelling `--self-check`. | yes | S to M: the silent tools must first print a tally |
| refusal-says-why **[G]** | D11-s6-03, D11-s6-04, D11-s6-05 | `tools/pr/prepr.sh`, `tools/policy/policy_lint.mjs` | One `refuses <file> <text>` helper: the fixture exists, the status is non-zero and the named text appears. The single-hook fixtures get the other required hooks. | yes, for the loops that use it | S |
| retire-dead-tools | D11-s4-04 (+ s4-02, s4-06), D11-s5-03 (+ s5-04, s5-05), D9-s3-75 | `tools/audit/seat/` | Delete `a1_dispatch_arms.sh`, `ancestry_calls.sh`, `ci_predict_replay.sh`, `r9_rc_bus_fetchhead.sh`, `row_position.py`, `verify_eight.py`; h8 and h9 are repaired or deleted. The wiring check refuses a seat program without a control unless listed with a reason. | yes | S |

Order inside A: retire first (less to cover), then no-work, runner, says-why, exit-status.
Traps: `verify_eight.py` is named in `tests/closure.py` 670, 740 and `tests/entities.py` 42146 to 42176; `ancestry_calls.sh` in `tools/ci/shards.py` 99; `r9_rc_bus_fetchhead.sh` in `ref_privacy.py` 708; the others in `rotation.json` and the closure tables.
`tests.yml` is also edited by R13-OWNER-CI-TIME and R13-GATE-test-box: take turns, no edge. R13-GATE-one-door's F7 (an end mark per test script) is the same idea for `tests/run.sh`; do not build it twice.

**refusal-floor [G]**: D11-s4-05, D11-s5-02, D11-s1-04, D11-s7-02, D11-s6-02, D11-s3-02. About 950 refusals by the finders' overlapping counts can go unseen. **Do not backfill.**
Owner `tools/audit/seat/selftest_mutants.py` (plants a few dozen by hand today): on a pull request, neuter only the refusal sites its diff adds or edits, and refuse a survivor. Write rows now for three places that guard a merge or a write: `merge_train.policy_gate`, `app_approve.sh`, `ruleset_cutover.py`.
Closes the class for new code only, and should say so. Size M, after A. Measure the seconds first (the finder says 1 to 60 per site); above about two minutes on a median pull request, run it nightly on changed tools.

## B. R13-RECORDS-one-reader, M. Merges, runs and verdicts are each read in one place
| mech | findings | owner file | change | closes? | size |
|---|---|---|---|---|---|
| verdicts-one-reader **[G]** | D13-s2-01 (+ D13-s1-01), D13-s2-02, D13-s1-02 | `tools/audit/seat/batch_build.py` (`VERDICT_REF`, 49) moved to a small shared module | One function lists every verdict for a pull request, from comments and refs, and every pull request a merge carried; `review_strength.py` and `policy_lint --stats` call it. The self-test refuses a taught class that no list judges. First-verdict yield is 0.698, not 0.852. | yes for verdict homes, if `agreement.mjs` pairs the JS reader with it | M |
| verdict-posted-once | D13-s1-03 (+ D14-s1-04) | `tools/pr/app_comment.sh` | It reads the thread and refuses a verdict line and nonce already there; the counter does not take a repeat as a round. | yes | S |
| runs-one-reader **[G]** | D13-s3-02, s3-05, s3-03, s3-01 | `dev/audit/rounds/round4/D11/dora_keys.py`, `tools/audit/round4/D11/governance_cost.py` | All rates over concluded runs up to the merge, cancelled ones counted beside them; membership by ancestry, not first parent. `GOV` is derived from `gate.MACHINERY_JOBS`. | the split yes; the rest no | S |
| cancel-cause | D14-s2-02 (+ D14-s2-73) | `tools/audit/seat/ci_pause.py`, `dev/audit/harnesses/livehead_cancels.py` | The pause publishes its run ids; the detector subtracts them, and prints "not known" without them. | no | S |

`round_metrics.py` and `plan_page.py` are hot in R13-PLAN-one-date: B after it, or the cards below in its lane.

## C. R13-TESTS-honest-counts, M. Records, lists and budgets follow the code
| mech | findings | owner file | change | closes? | size |
|---|---|---|---|---|---|
| record-follows-reading **[G]** | D14-s2-01, D11-s1-01 | `tests/class_ratchet.py` (45), `tests/cycle_lane.py` | A reading below its record is refused with the re-record command; the cycle lane gets a lower bound and `payload_b` is re-recorded down. | yes for these two lanes; check the other budget readers for the same arm | S |
| lists-read-from-code **[G]** | D14-s2-05, D8-s3-02, D14-s2-03 | `tests/entities.py` (5932, 15355), `tests/card.mjs` (21070) | The three checks derive their set from the package, the card's suffix tables and each slider's own min; an exemption carries a reason. | P6 and card reads yes | S |
| matrix-reads **[G]** | D12-s1-72 | `tests/generality_matrix.py` (113) | `combi_tank` uses the mapping the file already has at 556, one helper for both. 36 rows then run as the house they name. | yes | S |
| structure-counts | D7-s1-02, s1-72, s1-75 | `tests/structure.py` | Protocol declarations stop counting, a static method binds nothing, both writer counts use one rule. s1-02 moves its budget down; s1-75 may move one up (70 to 74): then state the reason instead of raising. | no | S |
| stress-per-family **[G]** | D9-s3-02 (+ s3-71), s3-74, s3-73; s3-72 and s3-76 by a sentence | `tests/stress.py` (2114) | Solve time is judged per feature family as well as over the sweep, from rows already captured; the hot-water kernel is metered apart. At most three rows for paths an install can take; the script runs on every full gate, so show the added seconds. | no, it narrows | S to M |

`tests/entities.py` is hot for many product groups: keep C's part to its named lines. Before the big solver moves, land stress-per-family: it is the guard those moves will be judged by.

## D. R13-REPLAY-one-loader, M. One way to read a home's download
| mech | findings | owner file | change | closes? | size |
|---|---|---|---|---|---|
| bundle-one-loader **[G]** | D15-s3-04, s3-71, s3-74, s1-74, s1-75, s2-76 | `tools/replay/debug_ingest.py` (`load_bundle`, 74) | The loader refuses an empty replay half and hands out the home's time zone, configuration, readings in kW and how far prices reach; `debug_replay`, `regret_oracle`, `r10_scores_envelope` read nothing else. A replay beyond the last price prints it. | yes, with a check that no other program parses a bundle | M |
| replay-checks-read-home **[G]** | D14-s3-04, s3-77, s3-78, D15-s2-06 | `tests/replay.py` (207, 306, 3624) | The invariants get the install's units, currency and options. Dropped background tasks are counted by name, not run. | P8 in replay yes | S |
| asked-is-answered **[G]** | D15-s2-81, D9-s3-03, D4-s3-10 | `tools/replay/install_replay.py` (552), `release_speed.py` (178), `tests/card_drift.mjs` | Non-zero while any registered install did not run, unless `bundles.json` names the reason; renamed settings in the descriptions are corrected. Two drift states throw when their element is missing. | no, three places | S |

Seen beside it, not a finding: `debug_replay.main` prints `smoke_verdict=fail` and returns 0. D before any product group that proves itself by `install_replay` or `release_speed`, and before card E13-BUNDLE.

## E. R13-AUDIT-universe, S to M. What the next round's finders count with; not before the fix phase's product work
| mech | findings | owner file | change | closes? | size |
|---|---|---|---|---|---|
| audit-universe **[G]** | D16-s1-05, s2-03, s1-04, s1-78, D12-s2-05, D1-s1-74 | `tools/audit/product_reads.py`, `tools/audit/enumerate.py` | The recorder patches loaded modules too and opens a pass round every writing entry. A cell or level no run can witness is given its state or leaves the universe, and the self-test refuses one that is neither. | yes for unreachable cells | M |
| class-ledger-checked **[G]** | D14-s3-01, s2-74, s2-04, s2-75 | `tools/audit/fold_ledger.py` | `check` refuses a closed round with no judge record, an entry that disagrees with `class_ratchet.json` and a detector command that gives no count. Three dead anchors in `p2_fact_twice.py` are moved or dropped. | yes for the two files' drift | S; after card E13-FINDER-RECORDS, or it reddens main |

## Into open groups, or by a sentence
| mech | findings | goes to | change, size |
|---|---|---|---|
| merge-origin-check **[G]** | D11-s2-01 (+ s4-01 done) | **R13-GATE-no-admin**, F5 | a job on the push to main asks that each commit is a merge with a green gate, a stamp or the nightly record; closes the class; S |
| approval-needs-verdict **[G]** | D11-s2-02 | **R13-GATE-writer-reviewer** | its approved rule 4 refuses a merge with no standing review; add: the batch names each member's verdict ref; closes it once all three callers ask |
| ci-time | D13-s3-04 | **R13-OWNER-CI-TIME** | measure pin shards that start once the head has settled; S |
| held-run-one-script | D11-s7-05 | **R13-OWNER-CI-TIME** lane (same file), else A | the workflow copies call `approve_held_runs.sh` from the base; closes it; S |
| selftest-own-checkout | D11-s4-03 | **R13-LOOPS-end** (open carries, same file) | the self-test starts a copy in a throwaway repository; it moved four clones, so do it early; S |
| critical-path-live **[G]** | D11-s2-08, D11-s2-09 | **R13-ROSTER-derived-done** as a carry; not in its design | `roster_lib` derives the path from open `after` edges, or reads "unavailable" when no id is in the roster; `brief_lint` warns on a missing file. Correct both files by hand today; S |
| policy-one-place | D11-s2-03, 04, 05, 06, s7-04, s3-07 | **R13-POLICY-standin** (owner approves) | six short texts, after R13-GATE-writer-reviewer, else they are written twice; S |
| decisions-linted | D11-s2-07, D11-s2-10 | **R13-POLICY-standin** | `policy_lint` citations read the decisions in force, with a moved-to map; status against superseded-by; closes it; S |
| user-docs | D10-s2-74, s2-75, D7-s3-71 | **R12-TEXT-verify-docs** | two README repairs; D7-s3-71 by one sentence in `D7.md` that the module line suffices; S |
| small-tool-batch | D10-s1-78, D7-s4-78, D8-s2-72, D11-s5-06 **[G]**, D11-s6-06 **[G]** | last commit of A | one line and one self-test row each; S |
| score-target | D7-s4-76 | **R13-ARCHITECT-PLAN** | no code: the plan says what the target costs and asks the owner |
| merged-tree-check | D14-s1-03 | no group | a floor of 7 heads with unknown causes; I propose the plan declines a build |

R13-GATE-one-door, R13-GATE-test-box and R13-PLAN-one-date cure no open finding here; one-door's #5040 cured D11-s4-01, loops-end's #5038 cured D11-s5-07.

## The 17 open cards (all accepted by the owner on 31 December)
| card | place | cheapest honest way to settle it |
|---|---|---|
| E13-T-band_model_gap | with E | `objective.json` 59 still reads null: set 0.2, run the grid read before and after (0.0201 both) |
| E13-D12-LEDGER, E13-D16-LEDGER | E | the six seats' ledgers exist on `handoff-wip/finder-r13-D12-s*` and `-D16-s*` (549 and 322 lines, unread for quality): merge, run the reader, close at more than 3 and more than 4. Needs no tool repair |
| E13-TOKEN-LEDGER | R13-CLOSEOUT-CLEANUP | rows land: 414 files on `cloud-telemetry` today. Collect once, print tokens per change; the wave scripts still lack the publish line |
| E13-BUNDLE | D | D15 had material and has findings; the install-day half waits for `regret_oracle` to read a real file (D15-s3-71), then one local run |
| E13-COVERAGE-SHORT | R13-POLICY-full-universe | read the coverage rows of round 13's reports; close per step at 1, name each short one |
| E13-FINDER-RECORDS | group of its own, S, records only | land round 12's reports and one JUDGE.json; the closing line goes to R13-POLICY-standin, the date reader to B |
| E13-ROUND-METRICS-CLOSED, E13-MERGE-GROUP-LINK | B | `produce` fetches round N's window and refuses empty files; each batch credits all its groups. Re-run on round 12 |
| E13-ROLE-CLAUSES | B, with D13-s2-02 | the same class map: map the unmapped words to a clause or to machinery |
| E13-GATE-RED-CAUSE | R13-GATE-one-door, its open part | one reason line from `gate.py`, read by `loop_ledger.py`; replay a sample of the 514 |
| E13-ESCAPE-FIELDS, E13-CAUSE-PER-BUG | R12-OWNER-BUG-CAUSE | write the owner's item rulings on the roster and mark scripted causes `derived`; one seat judges the 16 |
| E13-RULE-LINK | E, same file as class-ledger | two rules marked no class, two linked; print the count per round |
| E13-CARD-AFTER | R13-POLICY-standin | one sentence, then apply it to these 17 at the closeout |
| E13-HELD-OUT-CHECKS | group of its own, S, private | `plant_recall.py` and `finder_overlap.py` exist; finder half by counting after the judge, reviewer half needs five faults in this round's fix branches, so before the first fix is reviewed |
| E13-OPEN-AT-BASELINE | R13-ARCHITECT-PLAN | the plan's own register: every one of the 168 gets a home or a refusal |

## Not read
No test, self-test, harness or solver was run; every count is the finder's or the judge's. Finding records were read cut (mechanism to 520 characters, fix to 260, judge's note to 230; longer for some 20). The D15 records hold no mechanism, so D's shape rests on the code.
Not opened: the finders' harnesses; private files of the round; the 549 and 322 ledger rows; the designs beyond one-date's first 75 lines and gate-three's section on writers and reviewers; most of `tests.yml` and `governance.yml`; other seats' surveys (19 rows of `solver.tsv` were printed once, for the form).
"No caller" rests on a name search over tracked files, not on the lead's Mac, where a loop could still start one of the six tools.
