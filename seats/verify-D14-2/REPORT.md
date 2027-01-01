# verify-D14-2: D14, 14 findings of seat D14-s3

Counts: verify 5, weaken 6, refute 3, unresolved 0.
All runs on a shared 4-vCPU box, load1 2 to 9; counts and money are exact there, CPU ratios are provisional. My harnesses: `v_receipt.py`, `v_receipt_mc.py`, `v_gap.py`, `v_replay.py`, `v_mutants.sh`, `v_ledger.py`, `v_calls.py`, `v_seams.sh`.

## D14-s3-01: weaken, low

- **My number**: 0 of 12 rounds reported when their judge record is missing; violations 0 with every record and 0 with none
- **Metric**: rounds present in the ledger whose absent JUDGE.json makes fold_ledger.check print a violation
- **Method**: v_ledger.py: one synthetic judge record per ledger round built from the ledger's own instances, then each removed in turn
- **Attacks**: Mechanism holds for every round, not only 12. Weakened on two counts. (1) The tree I measure holds no JUDGE.json of ANY round, though the ledger has findings of rounds 1 to 12, so 'round 12's record is missing at the baseline' cannot be separated from how the audit tree was prepared; I did not look further. (2) The headline 16 is a list typed into the harness from issue titles, hooks no symbol and does not move under the perturbation; only the violation count (0 to 1) does, so 16 is unconfirmed here. Consequence is a developer's: the class universe and stop rule can read short. No house is affected.
- **Reproduced (V1)**: violations 0 absent, 1 planted (perturbation moves up as stated); 16 and 4 printed, both against a hard-coded list
- **Independent (V2)**: 0 of 12
- **Reachable (V3)**: Not product code; the check runs in governance CI on every pull request
- **Class (V3)**: N-silent-zero (agree)
- **Seam rule (V3)**: Yes for this tool: 4 lines, the two globs that matter (survivors and owner_only_records) plus two mentions

## D14-s3-02: verify, low

- **My number**: 170 readings marked stale by the replay's second clock alone (247 shipped, 77 with one clock)
- **Metric**: readings any reader marks stale over a 2 h install-away replay, shipped minus with InputReader's fallback clock set to the replay's
- **Method**: v_replay.py with V_FX=install-away: counts reading.problem == 'stale' per arm, no age recomputed; same 170 by a different definition
- **Attacks**: Fixture-dependent: on the synthetic day's first 12 h it is 0 stale in both arms (1296 fallback clock reads), so one of two fixtures shows it. Production is right: with no now= both clocks are the host's. Mutant: fault_hold.py, InputReader(hass, config) to InputReader(hass, config, enabled=False) leaves the synthetic-day replay at 0 offenders; and adds no failure in features, features_plan, features_surface, features_dhw, features_actuation, block_duty, guard_pins or dst_checks (baseline failures of the git-less copy subtracted); tests/entities.py was not run on it and tests/setup_outcomes.py neither. So staleness in the fault hold is a gap of those suites too, beyond the replay. Freezing the clock alone changes 0 published series and 0 offenders, so the proposed fix needs the off-clock invariant to gain anything. Same theme as D14-s3-03 and D14-s3-78 (what the replay double leaves out), different channel.
- **Reproduced (V1)**: 342 off-clock of 790 gates, 170 false stale, 0 and 0 when frozen; published difference 0 series
- **Independent (V2)**: 170
- **Reachable (V3)**: Only in the replay; a real install has one clock
- **Class (V3)**: P11 (nearest: a test double that differs from Home Assistant); P2 as guessed is arguable
- **Seam rule (V3)**: Partly: 7 clock reads, one of which (inputs.py:1195) is the seam; the readers built without now= (fault_hold.py:91, pump_arbiter.py:620, inputs.py:972, quiet_windows.py:387 and 440) need their own grep

## D14-s3-03: verify, low

- **My number**: 2 of 23 closed cycles hold a mean draw that is not the meter's; 0 listener calls
- **Metric**: cycles whose closed mean differs by more than 0.01 kW from my own integral of the recorded meter, first 12 h of the synthetic day
- **Method**: v_replay.py hooks CycleDraw.close and integrates the recorded rows itself; v_mutants.sh for the gap
- **Attacks**: Cost error is carried by 2 cycles out of 23, so the percentage is that day's and not a constant; on a 2 h install-away window 0 of 7 cycles differ. Production is right: delivering the events gives 0.00 %. Mutant in cycle_draw.py (share of the held time replaced by 0.5) passes the synthetic-day replay with 0 offenders, but tests/features_inputs.py kills it (34 of 386 checks fail), so this is a gap of the replay and not of the suite. No household effect.
- **Reproduced (V1)**: -4.58 % with 0 calls, -0.00 % with 276 delivered; energy 2.745 kWh in both (null control holds)
- **Independent (V2)**: 2 of 23 cycles
- **Reachable (V3)**: The unheard fallback runs in real Home Assistant only when an event is missed; the replay always takes it
- **Class (V3)**: P11 (agree)
- **Seam rule (V3)**: Yes: 19 lines including imports, covering the package's state-event listeners; the report-event variant has none

## D14-s3-04: verify, low

- **My number**: 10 of 10 ThermalState defaults flagged when the sensor read exactly that value in °F, 0 of 10 when read in °C
- **Metric**: no_default offenders for a published °C value equal to a default, with the reading handed over in source units
- **Method**: v_replay.py, truth table over replay.thermal_defaults() on the pure invariant
- **Attacks**: A false alarm, never a missed defect. Latent: the finder built the °F fixture by converting a committed one and reports both committed fixtures as °C, so the lane is not red today. Needs a reading that lands exactly on a default. Not a test gap, so no mutation applies.
- **Reproduced (V1)**: 0 in °C, 6 in °F, 0 normalised, 0 published values differ
- **Independent (V2)**: 10 of 10
- **Reachable (V3)**: Reachable when a Fahrenheit install is recorded as a fixture; no effect in Home Assistant
- **Class (V3)**: N-missing-unit-scale (agree)
- **Seam rule (V3)**: Yes: 12 lines, 3 of them the seam (306, 3779, 3848), the rest prose

## D14-s3-05: verify, low

- **My number**: 2 planted seams pass, the third fails
- **Metric**: largest number of N-record-before-send seams planted in a copy of the tree that tests/class_ratchet.py passes
- **Method**: v_ledger.py: dose response 0, 1, 2, 3 planted seams; counts 1, 2, 3, 4 against the recorded 3
- **Attacks**: Dose response equals the slack the finder read (2 for this class), so the 13 is real headroom and not a print artefact. Leave-one-out: the largest class is P1 with 4, so 9 stay without it. The script prints a request to re-record, and its docstring states one-sided by design; no option or job lowers a record. The seams admitted are only those the enumerators see. Developer consequence only.
- **Reproduced (V1)**: 7 classes, 13 seams; planted rc 0, tightened rc 1
- **Independent (V2)**: 2 of 2 slack seams usable in N-record-before-send
- **Reachable (V3)**: Developer gate, runs in the default gate
- **Class (V3)**: No exact class; nearest N-structure-blind (a ratchet that does not measure what it promises)
- **Seam rule (V3)**: Yes: it is the instrument's own output, 7 lines

## D14-s3-06: weaken, low

- **My number**: 1.264 on the synthetic day (3,500,089 to 4,424,209 calls), 0.250 on the recorded install's first hour (49,950,129 to 12,495,419)
- **Metric**: package PY_START events inside _async_update_data, summed over the replayed cycles, new commit over old
- **Method**: v_calls.py (sys.monitoring, setup excluded) on both fixtures; the same commit twice as null control; V_CPU=1 for process CPU per cycle
- **Attacks**: The growth belongs to one fixture. On the DHW-only synthetic day it is real and even (+26 %, +32 % in the median cycle, 1.262 to 1.285 with any one cycle left out). On the recorded install's first hour the package calls FELL between the same commits. Process CPU per cycle agrees (load1 1.1 to 1.3, BLAS set to one thread, thread factor not measured): synthetic median 61 to 79 ms, install median 26.4 to 10.2 s and total 154.9 to 46.1 s; the new commit run twice agrees within 2 % and 6 %. So the title's 'replayed day' is right, and work per cycle in general did not grow. The red half stands provisionally: cpu_ratio 2.90 to 3.12 in 4 of 4 baseline runs against 2.7082 and 2.49 to 2.55 at the older commit; loop_cpu_ratio 0.230 to 0.248 against 0.1838 (load1 7.7 at the end; the harness prints thread_factor 1.0 as a constant, so it was not measured). Those are --one readings against the fixture's budget, not the job's own graded verdict, which pools runs on a CI runner. For a house it is milliseconds per half hour; a developer meets a cost lane that can go red with no merge to blame.
- **Reproduced (V1)**: 4,707,413 against 4,049,228 calls (exact); cpu_ratio 3.01 and 3.07 against 2.52, loop 0.237 and 0.242 against 0.183 (provisional)
- **Independent (V2)**: 1.264 (synthetic), 0.250 (install-away, 5 updates)
- **Reachable (V3)**: Yes, _async_update_data is production; the size of the effect depends on the plant
- **Class (V3)**: N-solve-recompute is plausible for the repeated constant lookups; the creep past a per-merge band is not that class
- **Seam rule (V3)**: No: it is a comparison program that needs a commit, and lists functions rather than seams

## D14-s3-71: weaken, low

- **My number**: 180 SEK at a 5 s cycle phase, 0 at phase 0; 11 of 400 simulated months wrong with night charging (median 6.5, largest 14.1 SEK), 0 of 400 with evening peaks
- **Metric**: capacity line of the bill computed from raw hourly means minus that of the frozen receipt; then the share of simulated months where the two differ at 3 peaks and 45 per kW
- **Method**: v_receipt.py (full production cycles, own load, six cells) and v_receipt_mc.py (real PeakTracker, 1600 seeded months)
- **Attacks**: What the house does wrong: nothing; no command, plan or price changes. What is wrong is the past month's capacity line and total in the receipt the card lists and the monthly report carries, for good, while the ledger's own line corrects itself on the next cycle. Ordering fault: real and nearly always present, since cycles run on a relative timer and only one landing exactly on midnight escapes. Money: needs the month's very last metering hour to be a billed peak. The finder's 800 SEK takes 10 kW in that hour, 1 peak and 100 SEK per kW. With my load assumptions it is 2.8 % of months at 3 peaks and 0.8 % at 1 peak when the house charges at night, none otherwise. Nothing stops it today. Null controls: last hour below the peak gives 0; calling the tracker first gives 0. Needs a capacity tariff, which is off by default. High is not earned.
- **Reproduced (V1)**: 800.0 SEK and 8.0 kW; 0.0 with the order swapped
- **Independent (V2)**: 180 SEK at 5 s and 900 s phase, 0 at 0 s
- **Reachable (V3)**: Yes: ordinary coordinator cycles at any month end with a capacity tariff enabled; no stub behaviour involved
- **Class (V3)**: N-period-rollover (agree)
- **Seam rule (V3)**: For this seam yes (8 lines: the two calls and the freeze); it does not enumerate other period rollovers

## D14-s3-72: weaken, low

- **My number**: first-sample estimate 0 to 64 times the full-window one as shipped, 0 to 8 times once D14-s3-75 is corrected; 0 in 42 of 48 starts
- **Metric**: outdoor row's kWh after n settled intervals over the same row after the whole recorded window, for every start
- **Method**: v_gap.py on the two recorded meters' own interval means
- **Attacks**: Most of the finder's 15.54x swing is the duty counted twice (D14-s3-75): corrected, the same series moves 4x. The state is rare: the newest 192 samples are stored and restored, so a one-sample window comes once in an install's life, not after each restart. It needs a power meter and no outdoor sensor (both optional), and it lasts hours. The figure is a diagnostic, advisory sensor; nothing acts on it. tests/entities.py:10336 asserts a non-zero figure at one sample, so the behaviour is pinned on purpose or by accident.
- **Reproduced (V1)**: 720 h and 65.42 SEK at n=1, 180 h and 4.21 SEK at n=4, 0 with the 48-sample gate
- **Independent (V2)**: max 64x shipped, 8x corrected, at n=1 (synthetic); 14.5x and 5.5x (install-away)
- **Reachable (V3)**: Yes, once per install, on an install with a pump meter and no outdoor sensor
- **Class (V3)**: N-partial-window-extrapolation (agree)
- **Seam rule (V3)**: Yes: 5 lines; the other projection, ledger.pro_rata_factor, is listed

## D14-s3-73: refute, low

- **My number**: 0 of 12 install configurations publish a non-zero house-power row
- **Metric**: house-power row (currency per month) of the real sensor on payloads built by the production seams, over house meter yes/no, tariff on/off and interval 15/30/60
- **Method**: v_gap.py drives _track_realised_peak, _record_accuracy and _build_data_dict, then the sensor
- **Attacks**: The fallback is there in the source and the harness moves as stated, but the 30 EUR cannot be published. The series fills only when the tariff is enabled AND a house meter reads, and that same meter makes the row 0.00 by rule; with the tariff off the tracker returns before sampling. A removed meter leaves nothing behind: house_samples is not in the tracker's stored form. The finder states the same limit in its mechanism. What is left is dead code, and the wider fact that this row reads 0.00 on every install. Joined to D14-s3-74 by that precondition.
- **Reproduced (V1)**: 30.0 EUR on a hand-made payload, 0.0 with the price gated
- **Independent (V2)**: 0 of 12 cells
- **Reachable (V3)**: No: only from a payload no production path writes
- **Class (V3)**: P6 or N-dead-input is nearer than P2: the consumer's branch has no producer
- **Seam rule (V3)**: Yes: 3 lines, all in _gaps

## D14-s3-74: refute, low

- **My number**: 0 of 12 install configurations publish a non-zero house-power row, so the interval error reaches no figure
- **Metric**: as D14-s3-73
- **Method**: v_gap.py, the same cells; and peak_miss_sek on a 15-minute and a 30-minute series of the same hour
- **Attacks**: The default is wrong for a 30-minute install when called directly: 75.0 against 150.0. But the only production caller is the row D14-s3-73 shows to be 0.00 in every reachable state, at 15, 30 and 60 minutes alike. At a 15-minute interval the direct call is right (150.0, null control).
- **Reproduced (V1)**: 75.0 SEK short, 0.0 with dt_hours=0.50
- **Independent (V2)**: 0 of 12 cells; direct call 75.0 against 150.0
- **Reachable (V3)**: No: same precondition as D14-s3-73
- **Class (V3)**: No exact class; nearest N-dead-input for the unreachable row
- **Seam rule (V3)**: Partly: 13 lines, 12 of them unrelated defaults that callers may override; it does not list the callers that omit dt_hours

## D14-s3-75: weaken, low

- **My number**: 8.00 on the recorded synthetic day, 2.67 on the recorded install, 1.00 when the same pumps draw 20 W at rest
- **Metric**: mean(series) * 720 h over the energy the advisor prices (outdoor_load_kw * outdoor_hours), on recorded meters' interval means
- **Method**: v_gap.py on tests/replay fixtures
- **Attacks**: The arithmetic is wrong, and on real series rather than chosen ones. It vanishes for any pump whose meter never reads exactly 0, because a standby draw makes every interval count as running. Null control: constant load gives 1.000. The sensor is a diagnostic advisory: a household would undervalue adding an outdoor sensor, and the row may rank below hot water; no control reads it. Only installs with a pump meter and no outdoor sensor see it. Suite gap: sensor.py:2933 is the mutation already in place, and no check multiplies the two terms. D14-s3-72 measures partly this same error.
- **Reproduced (V1)**: 4.00 at 25 % duty, 1.00 corrected, 1.00 at 100 % duty
- **Independent (V2)**: 8.00 and 2.67; 1.00 with standby draw
- **Reachable (V3)**: Yes: pump meter that reads 0 at rest, no outdoor sensor
- **Class (V3)**: N-wrong-law (agree, nearest)
- **Seam rule (V3)**: Yes: 17 lines; the one faulty pair is sensor.py:2933-2934

## D14-s3-76: refute, low

- **My number**: 3 of 3 one-line production mutants of the idle-or-off-while-drawing shape are caught by the replay (9, 96 and 18 offenders)
- **Metric**: offenders tests/replay.py raises on the synthetic day for one-line production mutants that misreport a drawing pump
- **Method**: v_mutants.sh: entity.py action_mode answers 'idle' for hot water; optimizer.py answers the idle action while a plan exists; optimizer.py takes heat_pump_on from space power alone (the #1499 shape)
- **Attacks**: The truth table does have the hole: state 'idle' with heat_pump_on False and the climate action are not compared with the plan. But a real record carries heat_pump_on and power_kw, and the sibling checks on those two catch each mutant; the finder's record leaves power_kw out. The plan's builder sets heat_pump_on False only together with mode 'off', which the check covers. The #1499 mutant gives 9 'off' offenders and 9 on power_kw. I found no production line whose mutation the replay misses this way, which step 4 asks of a gap. The finder's own caveat adds that the wider check would flag a correct 'idle' under a block. A mutant that broke state, flag and power together would pass; I did not find one on a single line.
- **Reproduced (V1)**: 2 missed records, 0 with the wider check
- **Independent (V2)**: 3 of 3 mutants caught
- **Reachable (V3)**: The record shape was not reached by any mutant; the invariant itself runs nightly and on pull requests
- **Class (V3)**: P2 (agree, for the two differing state sets)
- **Seam rule (V3)**: Yes: 3 lines, the three comparisons

## D14-s3-77: verify, low

- **My number**: 3 of 4 wrong units pass on a EUR install ('SEK', 'XYZ', 'kWh'; 'EU' is flagged)
- **Metric**: monetary units that are not the install's currency and raise no offender from inv_unit
- **Method**: v_replay.py truth table over six units; v_mutants.sh for the production mutation
- **Attacks**: Mutant: currency.py figure_currency returns "XYZ": the synthetic-day replay shows 0 offenders. The pull-request suites do catch that coarse mutant (tests/features_cycle.py stops with an error; its baseline passes), so the gap is the replay's, not the suite's. The energy unit 'kWh' passing as money shows that the length test is no currency test. Real Home Assistant would show the wrong currency label; production derives every figure from one property, so nothing shows that today.
- **Reproduced (V1)**: 2 missed, 0 with the currency compared; 'EU' flagged, 'EUR' not
- **Independent (V2)**: 3 of 4 wrong units pass
- **Reachable (V3)**: Yes as a check: every replay runs it; no production fault is claimed
- **Class (V3)**: P8 (agree, as its missing detector)
- **Seam rule (V3)**: Yes: the rule lists lines 214 to 217, the whole branch

## D14-s3-78: weaken, low

- **My number**: 38 spawns closed unrun in 12 h (36 in 2 h of the recorded install), while 113 store saves and 4 loads did run
- **Metric**: calls of FakeHass.async_create_task in the replay, beside Store.async_load and async_save calls that executed
- **Method**: v_replay.py counts both sides; v_mutants.sh for the gap
- **Attacks**: The 20 of 6 cycles is exact and grows with the window. But 'cannot observe' is too wide: awaited store traffic runs in every cycle, and what is lost is spawned work only. The closing is stated in RestoringHass's docstring, so it is a known limit rather than a silent one. Mutant: coordinator.py, the restored month reports dropped on load: 0 offenders in the synthetic-day replay; suites: tests/features.py kills it with 2 checks beyond its baseline's one failure, so it is the replay's gap and not the suite's. Medium is not earned: it hides no known production fault, a household meets nothing, and D14-s3-71 would still need its own invariant. Same theme as D14-s3-02 and D14-s3-03.
- **Reproduced (V1)**: 20 dropped, 16 distinct; 0 dropped and 20 run when drained
- **Independent (V2)**: 38 in 12 h
- **Reachable (V3)**: Only in the double: real Home Assistant runs these tasks
- **Class (V3)**: P11 is nearer than I1: a double that omits what Home Assistant does
- **Seam rule (V3)**: Yes: 5 lines; the seam is replay.py:3623-3625 over harness.py:218
