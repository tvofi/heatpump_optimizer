# verify-D11-1, round 13

Harnesses: own_tree.py, own_controls.py, own_refusals.py, own_five.py, own_rank.py, own_policy.py; each header says how to run it.

| id | vote | severity | reproduced | independent |
|---|---|---|---|---|
| D11-s1-01 | verify | medium | 5 doubled accepted, 0 after re-recording, 10 clean ok; admitted 3.16-3.63; load1 16.66, thread_factor 1.08 (counts) | 5 of 5 admit a doubling (x3.63, 3.32, 3.16, 3.37, 3.16) |
| D11-s1-02 | weaken | low | hand_only=5, nulls_red=2; load1 5.25, thread_factor 3.74 (exit statuses) | 3 programs run by CI without their control, 2 not run by CI at all; 0 executed lines hold a control flag for any of the five |
| D11-s1-03 | verify | medium | 5 accepted and green; 0 with the case; load1 2.35, thread_factor 1.0 | 5 cut together: 0 of 18 tools self-tests change, tests/entities.py gains no failing check; cycle_lane driven for real goes rc 1 -> 0 |
| D11-s1-04 | weaken | low | 260 of 986 in 92 instruments; perturbation 1 -> 0; load1 6.71, thread_factor 1.0 | 60 of 60 sampled sites survive, 24 of 24 controls caught; about 10 of 60 (17 %) are not judging refusals, so near 217 of 260 |
| D11-s2-01 | unresolved | critical (the finder's word, not tested) | not run: the harness needs records from GitHub (fetch_prs.py, rule suites, the api cache), which the seat's task forbids reading; asked the orchestrator twice, no answer before the return | merges: none, same reason; tree half: 1 live toggle tool without a cutover check |
| D11-s2-02 | unresolved | high (the finder's word, not tested) | not run: the harness needs records from GitHub (fetch_prs.py, rule suites, the api cache), which the seat's task forbids reading; asked the orchestrator twice, no answer before the return | none, same reason |
| D11-s2-03 | weaken | low | 3; 2 perturbed; load1 about 3, thread_factor 1.0 | 2 of 3 pairs are a live contradiction at the baseline |
| D11-s2-04 | verify | low | not run: standards.py needs the GitHub api cache, which the task forbids reading; its recorded output says 14, and the count rests on the tree alone, where my own count also gives 14 | 14 of 18 contracts (12 without the stubs) |
| D11-s2-05 | verify | low | not run: standards.py needs the GitHub api cache, which the task forbids reading; its recorded output says 14 rows | 6 of 6 obligations have no text |
| D11-s2-06 | verify | low | 159 (98 at the previous baseline); load1 about 3, thread_factor 1.0 | 159 entries, 43,539 bytes, 81 last dated before December |
| D11-s2-07 | verify | low | 32; 33 perturbed; 27 resolvable; thread_factor 1.0 | 35; 36 perturbed; 27 resolvable by name |
| D11-s2-08 | verify | medium | 9 unpublished, 0 perturbed; load1 2.35, thread_factor 1.0 | 9 of 9 ranked last, 0 after the update; 60 of 60 groups in one rank; load1 12.9 |
| D11-s2-09 | weaken | low | 3 silent, 2 lost overlaps; 2 and 0 perturbed; load1 3.91 | 3 entries, 1 of them a misspelling that hides an overlap (2 pairs) |
| D11-s2-10 | verify | low | 1; 0 perturbed; thread_factor 1.0 | 1 of 18 decisions |

## D11-s1-01: verify, medium

- **value**: 5
- **metric_definition**: scenarios of cycle_lane.py whose clean payload_b could be multiplied by 2 and still be at or under the recorded limit
- **method**: cycle_payload.py as its header says; own_controls.py reads one clean run and computes limit/clean per scenario and per channel
- **reproduced**: 5 doubled accepted, 0 after re-recording, 10 clean ok; admitted 3.16-3.63; load1 16.66, thread_factor 1.08 (counts)
- **independent_value**: 5 of 5 admit a doubling (x3.63, 3.32, 3.16, 3.37, 3.16)
- **attacks**: Development process only: no household meets it. Perturbation (records set to the clean reading): 5 -> 0. Null: clean arm ok 10 of 10. Leave-one-out: every scenario admits 3.16 to 3.63, dropping the top gives 3.37, so no single cell carries it. Other channels: solves 1.0, loop_calls 1.11, yields a floor, so the slack is payload_b's (retained bytes are loose by the declared 512-byte floor). Limit of the harm: a doubled payload today is still smaller than the size once recorded. Stops it today: nothing. Related: D11-s1-02 (the control that would show it is not started).
- **reachable**: yes, in CI: tests/run.sh:661 runs the lane in the gate; not a Home Assistant path, so no hastub question
- **class**: nearest I1 (a guard that no longer fires leaves the gate green)
- **seam_rule_enumerates**: yes: cycle_self_check.py runs all six arms; payload2x is the one that fails (rc 1), the other five read ok, so the phenomenon is in this one channel

## D11-s1-02: weaken, low

- **value**: 3
- **metric_definition**: tests/ programs that a CI step runs and whose own control no CI step starts
- **method**: hand_only.py as its header says; own_controls.py lists every executed line naming each program and counts those holding the control flag
- **reproduced**: hand_only=5, nulls_red=2; load1 5.25, thread_factor 3.74 (exit statuses)
- **independent_value**: 3 programs run by CI without their control, 2 not run by CI at all; 0 executed lines hold a control flag for any of the five
- **attacks**: Development process only: no household meets it. 5 reproduces, nulls 2 of 2 red. But for generality_matrix.py and house_plant.py the harness has an empty CI command list, so `exit status unchanged` holds vacuously: tests/run.sh:584 and :905 skip both and no workflow runs them as programs. They are on-demand tools and libraries, not gates; the title's `five gates` is three (host_probe.py, setup_outcomes.py, cycle_lane.py). house_plant.py's plain run IS its self-test. host_probe.py's work is partly pinned by tests/entities.py (one-round checksum). setup_outcomes.py nightly returns before its self-test, checked in the source. Of the three, one control is known red (D11-s1-01), which is where the medium harm is already counted. Perturbation: a run.sh line for host_probe.py takes the seam list 11 -> 10.
- **reachable**: yes for three, in CI; no CI path for two
- **class**: nearest N-orphaned-handoff; new class plausible (a control nobody starts)
- **seam_rule_enumerates**: yes: lists 11 candidates of 20 self-testing tests/ files, the five among them, and drops one when it is wired

## D11-s1-03: verify, medium

- **value**: 5
- **metric_definition**: gate programs whose single verdict `if` can be cut with a red input then accepted and no CI control changed
- **method**: verdicts.py --with-controls and --with-case; own_five.py cuts ONLY the five lines as text and re-runs, whole against cut, every tools/ self-test whose program names them, and tests/entities.py; own_controls.py drives cycle_lane as a real subprocess on a red budget
- **reproduced**: 5 accepted and green; 0 with the case; load1 2.35, thread_factor 1.0
- **independent_value**: 5 cut together: 0 of 18 tools self-tests change, tests/entities.py gains no failing check; cycle_lane driven for real goes rc 1 -> 0
- **attacks**: Development process only: no household meets it. Test-gap mutations, all in non-test-harness files the gate runs: tests/coverage_ratchet.py:473, tests/cycle_lane.py:422, tools/ci/prelude.py:791, tools/ci/codescan_wait.py:179, tools/ci/ruleset_cutover.py:434, each `if X:` -> `if False and (X):`. The drivers mock their inputs; cycle_lane without mocks gives rc 1 on a red budget and rc 0 with the line cut. --with-case: 5 -> 0. Null: green accepted, red refused, unmodified. tests/entities.py, whole against cut: 63 FAIL titles in each (they fail in the clone without any cut too), the same but for the list order inside one title, so the suite notices none of the five.  A latent gap: no wrong acceptance happens while the lines stand. Overlap: two of the five sites are also in D11-s1-04's list.
- **reachable**: yes: prelude and codescan_wait run in required CI jobs, coverage_ratchet and cycle_lane in the gate; ruleset_cutover is run by hand
- **class**: I1
- **seam_rule_enumerates**: partly: gate_controls.py everything names the cut sites and reports new reds (its recorded run was read, not repeated: about 45 minutes), but it does not list gate programs that lack an entry-point case

## D11-s1-04: weaken, low

- **value**: 260
- **metric_definition**: sites whose refusing statement can be replaced by `pass` with the instrument's own --self-test green
- **method**: classify.py (re-reads the recorded census) and refusals.py --perturb; own_refusals.py draws 60 listed sites and 24 covered ones (seed 13, self-tests up to 25 s) and neuters them another way
- **reproduced**: 260 of 986 in 92 instruments; perturbation 1 -> 0; load1 6.71, thread_factor 1.0
- **independent_value**: 60 of 60 sampled sites survive, 24 of 24 controls caught; about 10 of 60 (17 %) are not judging refusals, so near 217 of 260
- **attacks**: Development process only: no household meets it. The count holds: 60 of 60 sampled green, 24 of 24 control sites red; 124 of 260 were eligible for the draw. Three attacks land. (1) The claim's second half is false on the finder's own record: gate_controls.json, arm survivors against null: doc_claims.py rc 0 -> 1, and tests/entities.py gains 5 FAIL titles, 4 of them about pinned refusals (a fifth is a list-order difference of a test already red), so some of the 260 are pinned by another CI program. (2) `judging` is loose: by my reading 9 of the 60 are usage or environment errors the finder says are counted apart (role_pack 353, agy_capacity_sample 338, carry_fold 99, review_carry 238 and 240, cloud_dispatch 2641, gh_calls 118, seat_gen 84, alert_list 302) and 1 is a failed external call (sweep_driver 90); one more is marked unreachable in the source (state_docs 637). (3) These instruments have live controls; single branches lack a case, which D11's scale puts below `a detector with no live control`. Aggregate: dropping doc_claims.py gives 0.248, share 0.264. Related: D11-s1-03 (codescan_wait 179 was in the sample).
- **reachable**: yes, in tools run by seats and CI; not a Home Assistant path
- **class**: I1
- **seam_rule_enumerates**: yes: the census lists every site by file and line (Python only, as it says)

## D11-s2-01: unresolved, critical (the finder's word, not tested)

- **value**: not measured
- **metric_definition**: merges of 2026-12-21..31 whose newest finished gate run at the head is not success and for which no receipt on origin names that head
- **method**: receipts.py and gate_at_merge.py read by a helper; only the tree half was executed: retired_path.py and --perturb for the toggle tool
- **reproduced**: not run: the harness needs records from GitHub (fetch_prs.py, rule suites, the api cache), which the seat's task forbids reading; asked the orchestrator twice, no answer before the return
- **independent_value**: merges: none, same reason; tree half: 1 live toggle tool without a cutover check
- **attacks**: Development process only: no household meets it directly. Not decided: 88 and 17 have no second measurement. What the tree shows: agy_cloud_admin_merge.py is present after v12.0.0 and has no cutover check (toggle_live 1, and 0 with VERSION read as 11.3.5), while standing-merge.md retires it at that cutover. Points for the judge: (1) a receipt is matched by the head's first 8 hex digits in a ref name or text, so one kept elsewhere or under a carried head counts as missing; the harness prints a count of receipts at other heads; (2) the rulings of 2026-12-23 and 2026-12-30 allow the switch-off with a stand-in, which bears on `critical`; (3) D11 grants critical where a merge can happen with a red required check, which the live tool makes possible; (4) the null is --perturb only, no gate-green merge is shown to pass. Related: D11-s2-02, and D11-s2-03 for the differing texts.
- **reachable**: the tool is in the tree and runnable by a seat with admin rights; whether it was used after v12.0.0 was not measured
- **class**: nearest I3 (a required check is skipped or has a bypassable boundary)
- **seam_rule_enumerates**: by reading, yes for the window (it walks every merge in it); not executed

## D11-s2-02: unresolved, high (the finder's word, not tested)

- **value**: not measured
- **metric_definition**: non-exempt merges with no merge verdict by another login before the merge, on the pull request or on a review ref
- **method**: unreviewed.py read by a helper; nothing executed
- **reproduced**: not run: the harness needs records from GitHub (fetch_prs.py, rule suites, the api cache), which the seat's task forbids reading; asked the orchestrator twice, no answer before the return
- **independent_value**: none, same reason
- **attacks**: Development process only: no household meets it directly. Not decided: 16, 7 and 3 have no second measurement. Points for the judge: (1) the headline 16 includes 6 whose merge verdict is on a review ref, so by the finding's own text the number without any verdict is 10; (2) only a 40-hex verdict counts, a shorter SHA reads as none; (3) a batch member reviewed under the batch's pull request reads as unreviewed unless a ref names it; (4) the three merged after `blocked` are the strong part and deserve a reading one by one; (5) the null is --perturb only. Related: D11-s2-01.
- **reachable**: not measured: whether the approval path skips the verdict needs the pull-request records
- **class**: nearest I3 (a required check is skipped or has a bypassable boundary)
- **seam_rule_enumerates**: by reading, yes for the window (every non-exempt merge in it); not executed

## D11-s2-03: weaken, low

- **value**: 2
- **metric_definition**: pairs of passages in RULINGS.md and a contract or the handover that oblige a seat to different acts at the baseline, read with the sentences around each quote
- **method**: divergence.py and --perturb; each pair read in context (own_policy.py prints the exemption code)
- **reproduced**: 3; 2 perturbed; load1 about 3, thread_factor 1.0
- **independent_value**: 2 of 3 pairs are a live contradiction at the baseline
- **attacks**: Development process only: no household meets it. 3 reproduces, 2 when perturbed, but the harness checks only that the quotes exist; the judgement is the reader's. Pair 1 (gate absent) is a live difference, widened by the ruling of 2026-12-30 (stand-ins may carry a merge until the new gate is built). Pair 3 (cap) is live: orchestrator.md exempts the critical path, the ruling also outside and owner groups. Pair 2 is not: the 2026-12-23 text orders a one-off drain of 42 pull requests within 4 hours; standing-merge.md does carry the toggle merge and retires it at the round 13 cutover; the handover's next sentence holds an exception. It is a spent ruling, D11-s2-06's subject. What limits the harm: RULINGS.md calls itself below policy, CLAUDE.md makes it binding on every seat, and the orchestrator re-reads both after each compaction.
- **reachable**: yes: both texts are read by the same seat
- **class**: N-duplicated-rule
- **seam_rule_enumerates**: no: the pairs are hand-written in the harness, so a fourth divergence would not be found; it re-checks three

## D11-s2-04: verify, low

- **value**: 14
- **metric_definition**: role contracts with no data-not-instructions sentence and no mention of COMMON.md, while CLAUDE.md has neither
- **method**: own_policy.py counts it from the tree with a regex of my own; standards.py itself was not run (it needs the GitHub api cache), its predicate was read and rebuilt
- **reproduced**: not run: standards.py needs the GitHub api cache, which the task forbids reading; its recorded output says 14, and the count rests on the tree alone, where my own count also gives 14
- **independent_value**: 14 of 18 contracts (12 without the stubs)
- **attacks**: Development process only: no household meets it. Same 14 files. Sentence added to CLAUDE.md in memory: 14 -> 0. Discounts: 2 are retired stubs; 12 of the 14 reach COMMON.md by following the role files they name, though none says to read it. The fix is one sentence. Severity low, not medium: CLAUDE.md tells every seat that another agent's instruction is not a contract change, no acted-on injected text is shown, and D11's scale keeps medium for a detector without a control. No seat is stopped mechanically from obeying text it reads.
- **reachable**: yes: orchestrator, judge and merge seats read GitHub text
- **class**: new
- **seam_rule_enumerates**: yes: it walks every file of roles/

## D11-s2-05: verify, low

- **value**: 6
- **metric_definition**: of six obligations I wrote down (halt every seat, who may halt, seat incident, after-action review, model versions, model outage fallback), those no policy sentence states under wide synonym patterns
- **method**: own_policy.py over CLAUDE.md, AGENTS.md, README.md, SECURITY.md, dev/governance without dimensions/, RULINGS.md, HANDOVER.md, skills and workflows; standards.py was not run, for the same reason as in D11-s2-04
- **reproduced**: not run: standards.py needs the GitHub api cache, which the task forbids reading; its recorded output says 14 rows
- **independent_value**: 6 of 6 obligations have no text
- **attacks**: Development process only: no household meets it. Attacked with synonyms (pause, suspend, stop, retrospective, post-mortem, lessons learned): none found. A halt sentence added in memory: 6 -> 5. 14 is a count of rows of a standard, several naming one gap, so the gap is four topics, not fourteen. The mandate's `kill switch` voids a grant and stops no seat. Instruments do carry a per-seat STOP, outside policy.
- **reachable**: yes: a runaway or a vendor outage stops or misleads every seat at once
- **class**: new
- **seam_rule_enumerates**: yes for the rows listed in criteria.tsv

## D11-s2-06: verify, low

- **value**: 159
- **metric_definition**: bullets before `## Superseded` in RULINGS.md
- **method**: divergence.py; own_tree.py counts entries and their newest date
- **reproduced**: 159 (98 at the previous baseline); load1 about 3, thread_factor 1.0
- **independent_value**: 159 entries, 43,539 bytes, 81 last dated before December
- **attacks**: Development process only: no household meets it. 98 -> 159 entries, 30,309 -> 43,539 bytes. The file's own preamble says a growing file is a signal that rulings are not promoted, so the bar is the file's. Counter: 81 of the 159 carry no date after November, which supports `not dropped`; entries of the current mandate are legitimate, so not all 61 are a fault. The three restated ones are quoted word for word in both files.
- **reachable**: yes: read at each orchestrator start and compaction
- **class**: N-duplicated-rule
- **seam_rule_enumerates**: partly: it counts the entries, and names three restated ones by hand

## D11-s2-07: verify, low

- **value**: 35
- **metric_definition**: (decision in force, backticked path with a file suffix) pairs matching no tracked file, directory or glob, any top directory
- **method**: retired_path.py and --perturb; own_tree.py with a wider token pattern
- **reproduced**: 32; 33 perturbed; 27 resolvable; thread_factor 1.0
- **independent_value**: 35; 36 perturbed; 27 resolvable by name
- **attacks**: Development process only: no household meets it. 32 with the finder's pattern (known top directories only), 35 with mine; one planted path adds one to each (33, 36). 27 have the file name elsewhere in both counts. Counter: a decision record describes its day, and a reader finds 27 of them by name; that is why it is low, but 0011 and 0013 are the identity and approval records seats are sent to.
- **reachable**: yes: seats are sent to 0011 and 0013 by CLAUDE.md
- **class**: N-move-stale-path
- **seam_rule_enumerates**: yes: every decision file is scanned

## D11-s2-08: verify, medium

- **value**: 9
- **metric_definition**: groups on the longest open after-chain, found by my own recursion, that the real dispatch_rank puts in its last rank
- **method**: staleness.py and --perturb; own_rank.py
- **reproduced**: 9 unpublished, 0 perturbed; load1 2.35, thread_factor 1.0
- **independent_value**: 9 of 9 ranked last, 0 after the update; 60 of 60 groups in one rank; load1 12.9
- **attacks**: Development process only: no household meets it. My chain is the library's, 9 groups with no tie. With the committed file all 60 groups of the roster share the last rank, so the queues cannot tell a critical group from any other; with the file brought up to date exactly the 9 change and 0 others (null). Counter: round 13's waves have not begun and the file is due at a wave edge. It fails: the file is dated 2026-11-21 with four round 11 groups, and the roster holds 35 carried round 12 groups and 25 of round 13, so it was not republished in the whole of round 12. It fails towards equal priority, never a wrong merge; the owner ranks critical-path work first in every queue (RULINGS.md 2026-11-09), and orchestrator.md names gate_priority.py for it.
- **reachable**: yes: read by gate_priority.py, merge_train.py, churn_guard.py, owed_watch.py
- **class**: N-staleness
- **seam_rule_enumerates**: yes: the grep finds the readers of the published file

## D11-s2-09: weaken, low

- **value**: 1
- **metric_definition**: `files` entries of the live roster that name no tracked path and are not an output still to be written or a file a group deletes
- **method**: roster_files.py and --perturb; own_tree.py lists `files` and `hot_files` entries
- **reproduced**: 3 silent, 2 lost overlaps; 2 and 0 perturbed; load1 3.91
- **independent_value**: 3 entries, 1 of them a misspelling that hides an overlap (2 pairs)
- **attacks**: Development process only: no household meets it. 3 reproduces, 2 when strings.js is repaired, lost_overlaps 2 -> 0. My list of `files` gives the same three. One is the fault: PLAN.md is the plan group's own output, and req_typed.py is an evidence file of a past round that is gone; neither hides a conflict. hot_files holds bare file names by custom (55 entries), strings.js among them twice, so a check must accept those. Consequence is real but rare: two pairs that edit strings.json run without an order, and both wait for the same plan group, which re-cuts the roster first. Low stands.
- **reachable**: yes: brief_lint.mjs is run on every roster change
- **class**: N-swallowed-failure is a stretch; nearest I4, otherwise new
- **seam_rule_enumerates**: yes: every `files` entry of the roster is resolved

## D11-s2-10: verify, low

- **value**: 1
- **metric_definition**: decisions with an accepted status whose first 40 lines say lapsed, expired, replaced by or has ended
- **method**: staleness.py and --perturb; own_tree.py over all 18 decisions
- **reproduced**: 1; 0 perturbed; thread_factor 1.0
- **independent_value**: 1 of 18 decisions
- **attacks**: Development process only: no household meets it. 1 in both, 0 when the status is read as superseded. 0006, the sibling with the same note, reads superseded by 0007, so the repository's own practice is the bar. Counter: the note is in the same file, a few lines lower, so a person is corrected at once; only a reader of the status field alone is misled. Lowest of the unit.
- **reachable**: yes, by any reader of the status field; no script found acting on it
- **class**: N-staleness
- **seam_rule_enumerates**: yes: the grep prints status and lapsed lines of every decision
