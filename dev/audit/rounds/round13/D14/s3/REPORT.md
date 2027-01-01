# D14-s3, audit round 13: recurring bug classes on the nightly-replay axis

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Universe: 88 classes (`python3 tools/audit/enumerate.py d14-classes`).

## Method

The nightly replay (tests/replay.py) was run as it is, then under 27 one-transform variants of its two fixtures (units, currency, DST, month end, stale, bad and missing input, restart, order, weather), comparing every published series with the unmodified replay. Published figures were checked against the recorded meter and feed. Every ledger detector or barrier command was run once. The replay lane was then judged as an instrument: its clock, its events, its unit handling and its cost history. Runs overlapped on 4 vCPUs, so the timings quoted are only those retaken alone.

## Findings

### D14-s3-01 (low, hygiene, N-silent-zero): The class ledger check passes while the closed round 12 was never folded in

At the baseline fold_ledger.py check exits 0 although round 12 is closed (VERSION 12.0.0), no round-12 JUDGE.json is in the tree, and none of the 16 classes the open round-12 issues name gained an R12 instance in the ledger.

check() derives its survivor set from the JUDGE.json files that exist, so a round whose record is absent contributes zero survivors, the same answer as a round with none. The ledger holds 5 R12 instances in 2 classes, and 4 of the 16 named classes (N12-scope-mismatch, N12-feature-ungated, N12-objective-shape, N12-reset-scope) are not ledger keys, so the D14 universe and the stop rule both read short.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/ledger_round_gap.py`
- Value: 16 classes; load1 1.0, thread_factor 1.0
- Metric: classes named by open round-12 issues with no R12 instance in bugclasses.json; violations of check with and without a round-12 record
- Hook: `tools/audit/fold_ledger.py:check`
- Perturbation: judge_files gains one round-12 record with an unplaced survivor: violations go 0 -> 1
- Property: A coverage check enumerates its obligation from the artefacts that happen to exist, so a missing artefact reads as an empty clean one.
- Seam rule: `grep -rn "round\*/JUDGE.json" tools tests .claude/workflows`
- Fix and barrier: Make check require a judge record, or a recorded exemption, for every round from the first in-tree one to the VERSION major, then fold round 12. Barrier home: fold_ledger.py check in governance.yml and prepr.sh, under 1 s.

### D14-s3-02 (low, bug, P2): The nightly replay freezes dt_util only, so 170 fresh readings are judged stale

In a 2 h replay of install-away.json, 342 of 790 InputReader._age_gate calls judge a reading at the wall clock, and 170 of those readings are marked stale that the replayed instant calls fresh.

entry_reader without now= falls back to datetime.now(UTC). pump_arbiter, duty_switch and fault_hold build readers that way, and run_fixture freezes homeassistant.util.dt alone. In production the two clocks agree. In the replay the pump arbiter and duty switch always run on missing inputs, and no invariant says so: published series differ in 0 places, offenders are 0 in both arms.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_clock.py`
- Value: 170 readings; load1 10.57, thread_factor 1.0
- Metric: readings marked stale at the wall clock that are within their limit at the frozen cycle clock, 2 h window
- Hook: `heatpump_optimizer.inputs:InputReader._age_gate`
- Perturbation: inputs.datetime.now answers the frozen instant (arm frozen): off_clock 342 -> 0, false_stale 170 -> 0
- Property: A replayed cycle holds two different answers to "now", so a path reading the second one is exercised only in its degraded branch.
- Seam rule: `grep -rnE "datetime\.now\(|time\.time\(" custom_components/heatpump_optimizer`
- Fix and barrier: Have the reader fall back to dt_util.utcnow, or have replay.py freeze inputs.datetime, and add an off-clock count of 0 to the replay as an invariant. Barrier home: tests/replay.py; no extra replay needed.

### D14-s3-03 (low, bug, P11): The nightly replay fires no state-change event, so booked cost is 4.6 % off unnoticed

Replaying synthetic-dhw-only.json 00:00-12:00 delivers 0 calls to the 2 registered heat_pump_power listeners and books 1.147 SEK where the recorded meter times the recorded price is 1.202 SEK (-4.58 %), with 0 invariant offenders.

run_fixture sets states at cycle instants and calls no listener. cycle_draw.attach therefore hears nothing, CycleDraw.close falls back to the closing reading, and each run is booked one interval early at the previous price. With the recorded changes delivered the booked cost equals the meter integral, so production is right and the replay grades the fallback path.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_events.py`
- Value: -4.58 %; load1 3.09, thread_factor 1.007
- Metric: 100*(published lifetime heating cost / minute integral of recorded meter x recorded price - 1) at the last replayed cycle
- Hook: `heatpump_optimizer.cycle_draw:attach`
- Perturbation: each recorded change between two cycles is set and its listeners are called at its own instant (276 calls): cost error -4.58 % -> 0.00 %
- Property: The replay double omits an input channel Home Assistant delivers, so event-driven code runs only its unheard fallback and no invariant compares the books with the recording.
- Seam rule: `grep -rnE "async_track_state_change_event|async_track_state_report_event" custom_components/heatpump_optimizer`
- Fix and barrier: Deliver the recorded rows between cycles to the registered listeners, and add an invariant that booked energy and cost equal the meter integral within 1 %. Barrier home: tests/replay.py; no extra replay needed.

### D14-s3-04 (low, bug, N-missing-unit-scale): The replay no_default invariant flags a correct install whose sensors report in °F

With the install-away temperature sensors reporting in °F, inv_no_default raises 6 offenders in 8 cycles on values identical to those the °C replay publishes with 0 offenders.

readings is filled with float(state) in the source unit and compared with published °C, so a published 5.0 or 22.0 that a sensor did read (41.0 or 71.6 °F) counts as a constructor default. Both committed fixtures are in °C, so the lane stays green until a °F install is recorded.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/no_default_units.py`
- Value: 6 offenders; load1 7.83, thread_factor 1.0
- Metric: no_default offenders over a 2 h replay with °F sources, on values equal to those of the °C replay
- Hook: `tests/replay.py:inv_no_default`
- Perturbation: the readings handed to the invariant also carry their °C value: 6 -> 0
- Property: An invariant compares published model-unit values with raw source-unit readings.
- Seam rule: `grep -n "readings" tests/replay.py`
- Fix and barrier: Normalise each reading by its unit_of_measurement before inv_no_default. Barrier: a °F pair in controls() of tests/replay.py, under 1 s.

### D14-s3-05 (low, hygiene, new): Seven class ratchets sit 13 seams above their count, so a new seam of the class passes

At the baseline 7 of the 27 class_ratchet.json records exceed the measured count by 13 seams in total, and class_ratchet.py exits 0 with one N-record-before-send seam planted in the package.

judge_count passes a count below its record and only prints a request to re-record. Seams closed since 0607c41b14 left slack in N-order-coupling 3, N-record-before-send 2, N-solve-recompute 1, N-stale-step-actuation 1, P1 4, P2 1 and P7 1. The docstring says the ratchet only ever tightens, and nothing tightens it.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/ratchet_slack.py`
- Value: 13 seams; load1 11.38, thread_factor 1.0
- Metric: sum over class_ratchet.json of recorded minus measured count; exit code with one planted seam
- Hook: `tests/class_ratchet.py:judge_count`
- Perturbation: the N-record-before-send record is lowered to its measured count: the planted run goes from exit 0 to exit 1
- Property: A one-sided ratchet whose record is not lowered when a seam closes admits that many re-introductions of the class.
- Seam rule: `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py | grep "below its recorded"`
- Fix and barrier: Lower the 7 records now, and fail (or auto-re-record on main) when a measured count is below its record. Barrier home: tests/class_ratchet.py, no added seconds.

### D14-s3-06 (medium, bug, N-solve-recompute): The replayed day makes 16 % more production calls than on 23 December; its cost check is red

Replaying synthetic-dhw-only.json makes 4,707,413 production function calls at the baseline against 4,049,228 at 7aaeca63f4 (2026-12-23), and on a quiet box the lane reads cpu_ratio 3.35 over its 2.7082 budget and loop_cpu_ratio 0.231 over 0.1838.

Per-cycle work grew over several merges: 2,543,551 calls at 203b4dfc72 (2026-11-04/05), 4,049,228 on 2026-12-23, 4,707,413 now. zone_physics._direct_span and _step_unvalved_1z and the buffer-loss helpers they call lead the added own time. Alternating runs on one machine give cpu_ratio 2.25, 2.46 (2026-12-11), 2.65 (2026-12-23) and 3.30, and loop_cpu_ratio 0.137, 0.174, 0.178 and 0.23. COST_CUTS and LOOP_CREEP_STEPS declare no step after 2026-12-13, and tests/stress.py passes at the baseline. The CPU figures are provisional: true; the call counts are exact.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/cycle_calls.py 7aaeca63f4 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Value: 4707413 calls; load1 2.51, thread_factor 1.0
- Metric: Python calls in package modules over the 48 replayed cycles of synthetic-dhw-only.json under cProfile
- Hook: `heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data`
- Perturbation: the production tree of 7aaeca63f4 replaces the baseline: 4,707,413 -> 4,049,228 calls, cpu_ratio 3.30 -> 2.65
- Property: Work per cycle grows across merges while each gate compares only with its own budget band, so the sum is seen by no merge.
- Seam rule: `python3 dev/audit/rounds/round13/D14/s3/cycle_calls.py <older commit> HEAD`
- Fix and barrier: Hold what is constant per solve (buffer loss and capacity, zone groups) outside the step loop, and gate the exact call count of the synthetic day as a ratchet. Barrier home: tests/replay.py on the pull-request lane, about 20 s.

## Non-findings

| claim | command | value |
|---|---|---|
| Null control: the same replay twice publishes the same series, both fixtures | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 0 series |
| N-unordered-tiebreak: PYTHONHASHSEED 0, 1 and 2, and reversed input and config order, change no published series | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 0 series in 6 variants |
| P8: a EUR feed changes unit labels and the cost wording only, no figure (syn); the install day publishes no change | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report (syn:eur, ins:eur)` | 14 label series, 0 figures |
| P8, N-missing-unit-scale: öre/kWh and SEK/MWh feeds equal the SEK/kWh replay to float rounding (syn) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 1 series, last-digit rounding |
| N-missing-unit-scale: W for kW changes nothing; °F for °C changes 0.1-degree rounding ties only on the DHW day | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 0 and 7 series |
| Harness gap: ins:ore differs in 84 series because run_fixture feeds price_series_entity past the unit reader, as the Tibber path does; not a production defect | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 84 series |
| P4: a 4e-15 °C input change on the install day moves the plan inside the stop tolerance; cost plus deferred cost moves at most 0.048 SEK | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report (ins:fahrenheit)` | 0.048 SEK of about 40 |
| P7: a window on the 2026-03-29 and 2026-10-25 transitions raises no invariant offender, and money, feed, energy identities hold | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_class_checks.py` | 0 broken |
| N-objective-as-money: cost_predicted equals the published schedule priced at the published price | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_class_checks.py` | 0 broken cycles, 104 when planted |
| N-partial-payload-parse: every schedule row inside the feed carries the recorded feed price | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_class_checks.py` | 0 broken cycles, 96 when planted |
| N-unmetered-reference: published lifetime energy equals the recorded meter integral on 4 replays | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_class_checks.py` | 2.745 kWh = 2.745 kWh |
| N-period-rollover: a window across the month end books the same energy as the unshifted one | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_class_checks.py` | 0 broken, 1 when planted |
| N-wrong-law: 8 °C colder outdoors raises the planned space energy and the baseline cost | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report (ins:colder)` | 8.17 -> 21.84 kWh; 46.73 -> 85.04 SEK |
| P1: nan, unavailable and 1e9 bursts over 30 % of the window raise no finite, no_default or cycle offender | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 0 offenders in 6 variants |
| N-staleness, N-no-expiry: sources that stop at a quarter of the window raise no offender and log one warning per condition | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 0 offenders, 0 repeated warnings |
| N-log-flood: no variant repeats a warning in more than 2 cycles; with the latch removed the no-weather day does | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/reintroduce.py` | 0 -> 1 planted |
| The replay unit detectors move on re-introduction: power scale, price scale, °F table | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/reintroduce.py` | 0->14, 1->45, 7->127 series |
| N-restart, N-future-clamp: a cold restart and a reload mid-window raise no offender, and the return ahead survives the reload (away invariant) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 0 offenders in 4 variants |
| N-unbounded-retention: the only containers growing over the day are DefrostDerate._factor_memo and AccuracyTracker.lead_pending, both capped in code (_FACTOR_MEMO_MAX, 512) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 2 growing, 2 capped |
| N-dead-input: of 242 option keys one has no reader (buffer_tank_heat_loss, a legacy key no page offers) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/dead_fields.py` | 1 unread, 0 offered |
| N-dead-input on the replay: keys that move no published series in one cycle of either fixture, all with a reader in dead_fields.py; the feature is off in the fixtures | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/dead_inputs.py` | 74 of 154 keys unmoved in one cycle, 1 without a reader; null arm 0 series |
| Peak-tariff price and peaks averaged move nothing in the first cycle and move the plan from the third: with no peak on record the threshold is a documented solver sentinel (tariff.py, threshold_kw) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report (ins:peak_price, ins:peak_avg)` | projected_peak_cost 82.98 -> 107.87 and 144.0 SEK |
| N-inverted-aggregate: the billed peak equals the brute-force mean of the three highest windows or days | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | 0 of 40 months, 40 when planted |
| N-partial-window-extrapolation: coverage_factor answers nothing before 24 settled hours and month over settled hours after | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | 0 of 149 instants, 47 when planted |
| N-event-misattribution: the replayed morning publishes one draw for the one shower recorded, none for the charge at 04:00 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | 1 event |
| N-reap-lock: shutdown terminates the worker before the solve releases the transport lock | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | 0 late, 1 when planted |
| N-stamp-claim-conflict: a branch that adds a claim merges over a claim-emptying stamp and keeps its own line and the new stamp | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | driver exit 0 |
| N-table-value: unit, emitter, era and fuse constants equal their defining values; the Göteborg Energi 49 SEK/kW row matches a public price report | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | 0 of 11, 1 when planted |
| N-copy-style: no shipped language mixes straight and curly double quotes | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | 0 in 6 languages, 6 when planted |
| N-entry-data-placement: 41 numeric options are also held in entry.data; scaling the data copy changes no published series | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/open_classes.py` | 0 series |
| N-name-sort: every entity family sorts as one run in every shipped language | `entities.py #1760; python3 tools/audit/archscore/vector.py <tree root>` | family_splits 0 |
| N-duplicated-rule: clone counts of the tree; known open D14-issue-4734, no new site judged | `python3 tools/audit/archscore/vector.py <tree root>` | duplication 3, shape 21, literal 97 copies |
| known open D14-s1-04 class N-comment-style still reproduces: units with a sentence over 40 words, unchanged against the base | `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py` | 1844 units, 0 added |
| P10: every kernel arm of tests/replay.py passes; its only failures are cycle_cost (D14-s3-06) | `PYTHONPATH=tests/hastub python3 tests/replay.py` | 232 of 234 pass |
| 27 class-ratchet enumerators with their null, perturbation and refuse controls: none over its record | `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test` | 27 controls run, 0 failed, 1 void (P4, #3785) |
| Barrier scripts at the baseline: features 6435, features_inputs 386, features_cycle 105, features_surface 1474, finite_boundary 167, dst_checks 162, doc_claims 493, optimality 116, ha_contract 131, structure, arch_score_head, stress, card.mjs, card_browser.mjs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/run_detectors.py` | all exit 0 |
| Instrument barriers at the baseline: merge_train, roster_sync, roster_edit, topic_grammar, record_row, pulse, relay_handoff_lag, check_scopes, selftest_scope, selftest_absorb, budget_raise_gate and body_push self-tests, shell_hazard, field_coverage, agreement | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/run_detectors.py` | all exit 0 |
| entities.py in a complete clone at the baseline; its two failures in the audit export are judged against this run | `PYTHONPATH=tests/hastub python3 tests/entities.py` | export: 2 of 3527 fail; clone: 2 of 3527 fail, two other checks that need a github.com origin; no check fails in both |
| I1: the mutation site inventory agrees with the ledger and the comment-only null control survives every driver in play | `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope full --max 6 --seed 13 --scripts tests/finite_boundary.py,tests/features_cycle.py` | 0 unpinned of 13417 sites |
| N-unmetered-reference census | `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r10_rca_sav_estimate.py census` | 6 of 6 cells, 0 out of band |
| N-approval-rebuy: no verdict was re-bought on an unchanged patch-id | `the file dev/audit/harnesses/r12_d14_gh_inputs.py wrote ($HOME/d14-gh-inputs.json), window 2026-12-30T00:00:00Z to 2026-12-31T19:15:35Z` | 0 of 20 pull requests |
| N-dispatch-overreach: 70 dispatches lost no ledger runner-minute | `the file dev/audit/harnesses/r12_d14_gh_inputs.py wrote ($HOME/d14-gh-inputs.json), window 2026-12-30T00:00:00Z to 2026-12-31T19:15:35Z` | 0.0 min |
| N-gate-yield: no blocked verdict in the window | `the file dev/audit/harnesses/r12_d14_gh_inputs.py wrote ($HOME/d14-gh-inputs.json), window 2026-12-30T00:00:00Z to 2026-12-31T19:15:35Z` | 0 of 43 |
| N-p2b-assembly-reader: 16 main push runs read; every name mismatch is the run-name rewrite of known D14-s1-84 | `the file dev/audit/harnesses/r12_d14_gh_inputs.py wrote ($HOME/d14-gh-inputs.json), window 2026-12-30T00:00:00Z to 2026-12-31T19:15:35Z` | 16 of 16 |
| N-postreview-merge-red: none of 6 re-carry merges was reddened, but none had runs at both ends | `the file dev/audit/harnesses/r12_d14_gh_inputs.py wrote ($HOME/d14-gh-inputs.json), window 2026-12-30T00:00:00Z to 2026-12-31T19:15:35Z` | 0 measured of 6 |
| known open D14-s2-81 still reproduces: n_staleness.py exits 1 on an import error without custom_components on the path | `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_staleness.py` | rc 1; rc 0 with custom_components on PYTHONPATH |
| Ledger self-consistency: totals, per-round sums, maxima, status against barrier, cited paths and schema enum | `python3 dev/audit/rounds/round13/D14/s3/ledger_check.py` | 0 bad rows of 88 classes |
| Harness gap: a window dated after the real clock logs a stamp-ahead warning every cycle, because two reader clocks disagree only in the replay (D14-s3-02) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py --report` | 24 of 24 cycles at 2027-03-28; 0 at 2026-03-29 |

## Coverage

| step | universe | examined | not reached | evidence |
|---|---|---|---|---|
| D14.M1 | 88 | 88 | - | ledger_check.py over 88 classes: 0 inconsistent rows; finding 01 on the unfolded round 12. |
| D14.M2 | 88 | 88 | - | Each examined class has a command that ran: its ledger detector or barrier (run_detectors.py, 59 cells), a replay variant (replay_variants.py), or its row of d14-gh-inputs.json (window 2026-12-30 to 2026-12-31T19:15:35Z). The 11 open classes the fixtures publish no figure for were driven at their seams (open_classes.py) or by the census the tree carries (comment_ratchet.py, archscore vector.py, entities.py #1760). Known D14-s2-81 and D14-issue-3757/4767 seams met, not re-reported. |
| D14.M3 | 88 | 88 | - | Replay detectors: 27 variants, 23 of them on both fixtures, four re-introductions move them, twin null 0. class_ratchet.py --self-test: 27 classes, null and perturbation controls pass. Findings 02, 03, 04. |
| D14.M4 | 88 | 88 | - | Production classes swept through the replay variants for new seams: no production finding. Finding 06: the replay cycle_cost invariant breaks at the baseline on a quiet box. |
| D14.M5 | 88 | 88 | - | Barrier and home checked for all 53 barriered classes (paths exist, commands run); ratchet slack is finding 05. Stop rule not met: the ledger shows 58 classes gaining an instance in R11, open round-12 issues name 16 more that it does not hold (01), and cycle_cost is a new replay break (06). Gate seconds: class_ratchet 228 s contended, replay 1288 s quiet. |

Redispatched items: D14.M2: C1 examined, C2 examined, C3 examined, C4 examined, C5 examined, C6 examined, C7 examined, C8 examined, C9 examined, C10 examined, C11 examined, C12 examined, C13 examined, C14 examined, C15 examined, C16 examined, C17 examined, C18 examined, C19 examined, C20 examined, C21 examined, C22 examined, C23 examined, C24 examined, C25 examined, C146 examined, C149 examined; D14.M3: C26 examined, C27 examined, C28 examined, C29 examined, C30 examined, C31 examined, C32 examined, C33 examined, C34 examined, C35 examined, C36 examined, C37 examined, C38 examined, C39 examined, C40 examined, C41 examined, C42 examined, C43 examined, C44 examined, C45 examined, C46 examined, C47 examined, C48 examined, C49 examined, C50 examined, C51 examined, C52 examined, C53 examined, C54 examined, C55 examined, C56 examined, C57 examined, C58 examined, C59 examined, C60 examined, C61 examined, C62 examined, C63 examined, C64 examined, C65 examined, C66 examined, C67 examined, C68 examined, C69 examined, C70 examined, C71 examined, C72 examined, C73 examined, C74 examined, C75 examined, C76 examined, C77 examined, C78 examined, C79 examined, C80 examined, C81 not_reached, C143 examined, C144 not_reached, C147 not_reached, C150 not_reached; D14.M4: C82 examined, C83 examined, C84 examined, C85 examined, C86 examined, C87 examined, C88 examined, C89 examined, C90 examined, C91 examined, C92 examined, C93 examined, C94 examined, C95 examined, C96 examined, C97 examined, C98 examined, C99 examined, C100 examined, C101 examined, C102 examined, C103 examined, C104 examined, C105 examined, C106 examined, C107 examined, C108 examined, C109 examined, C110 examined, C111 examined, C112 examined, C113 examined, C114 examined, C115 examined, C116 examined, C117 examined, C118 examined, C119 examined, C120 examined, C121 examined, C122 examined, C123 examined, C124 examined, C125 examined, C126 examined, C127 examined, C128 examined, C129 examined, C130 examined, C131 examined, C132 examined, C133 examined, C134 examined, C135 examined, C136 examined, C137 examined, C138 examined, C139 examined, C140 examined, C141 not_reached, C142 examined, C145 examined, C148 not_reached, C151 not_reached.

## Unfinished

- D14.M3: C81: I1 ran its inventory (0 unpinned of 13417 sites) and null control in a complete clone; its kill arm was not verified, because baselining every driver did not finish and a run limited to two drivers cannot judge a survivor. C144: config-flow currency seams, burst tests of 14 task spawns and await interleaving at 28 async_load sites need more than the replay drives; D14-s1 and D14-s2 hold those classes. C147, C150: the named classes were executed here, but the pre-fix historical re-finds, the quiet-night fixture and the call-order permutation over every interval were not; the committed fixtures hold no quiet night.
- D14.M4: C141, C148, C151: the q255 seam keys and 20 census candidates belong to D14-s2 and were not re-read. Seams that no replayed input reaches (services, config flow, card) were not swept here.

## Leads

- D14-s2: `.github/workflows/ci.yml` N-livehead-operator-cancel: d14-gh-inputs.json counts 25 class instances and 260.3 runner-minutes lost to cancels at live heads between 2026-12-30T00:00Z and 2026-12-31T19:15Z, 2 of them unattributed.
- D14-s1: `tools/audit/seat/bus.sh` N-orphaned-handoff: One handoff is stranded in the window: topic r13-nzone-proto-p1-p3, 56.7 h old, no pull request.
- D14-s1: `custom_components/heatpump_optimizer/grid_fee.py` SWEDEN_CATALOG ellevio_villa_effekt_2026: The row is labelled to 2026-05-31 and is still offered; Swedish press reports that Ellevio ended the villa capacity fee on 2026-06-01. Göteborg Energi announced time-of-use capacity fees from 2026-09-01 for remaining groups, so its row may be out of date too.
- unknown: `dev/audit/README.md` Round start, step 2: The documented command python3 tools/audit/archscore/vector.py custom_components/heatpump_optimizer exits 1 (FileNotFoundError); the tool takes the tree root and exits 0 with a dot.
- unknown: `custom_components/heatpump_optimizer/zone_physics.py` _direct_span, _step_unvalved_1z: The largest added own time on the replayed day between 7aaeca63f4 and the baseline (D14-s3-06); a CPU seat can measure it on the Raspberry-Pi class.

## Harnesses

- `dev/audit/rounds/round13/D14/s3/run_detectors.py`
- `dev/audit/rounds/round13/D14/s3/replay_variants.py`
- `dev/audit/rounds/round13/D14/s3/show_diff.py`
- `dev/audit/rounds/round13/D14/s3/reintroduce.py`
- `dev/audit/rounds/round13/D14/s3/replay_class_checks.py`
- `dev/audit/rounds/round13/D14/s3/open_classes.py`
- `dev/audit/rounds/round13/D14/s3/replay_clock.py`
- `dev/audit/rounds/round13/D14/s3/replay_events.py`
- `dev/audit/rounds/round13/D14/s3/no_default_units.py`
- `dev/audit/rounds/round13/D14/s3/cycle_calls.py`
- `dev/audit/rounds/round13/D14/s3/cycle_cost_ab.py`
- `dev/audit/rounds/round13/D14/s3/cycle_cost_bisect.py`
- `dev/audit/rounds/round13/D14/s3/dead_fields.py`
- `dev/audit/rounds/round13/D14/s3/dead_inputs.py`
- `dev/audit/rounds/round13/D14/s3/ledger_check.py`
- `dev/audit/rounds/round13/D14/s3/ledger_round_gap.py`
- `dev/audit/rounds/round13/D14/s3/ratchet_slack.py`

## Exposure

dev/audit/config/bugclasses.json (mechanisms, instances, detector ideas) and its git log; the known-open list in the task; d14-gh-inputs.json (GitHub pull-request, review and Actions records). Pre-fix commits read: none beyond production trees 203b4dfc72, 86376ab448, 7aaeca63f4 and first-parent merges to the baseline, for D14-s3-06. gh was not run. Two web searches read public pages on Swedish grid tariffs.

## Token ledger

publish-cloud exit 0: token_ledger: published 12 cloud row(s) and yield counts for h-d06e9dc11d253f4d to refs/heads/cloud-telemetry 64b41cdc67902756051dbd4ea51a85ecec85e980
