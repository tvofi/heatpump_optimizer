# Audit round 13, judge, pass 1

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Every verdict is in REPORT.json. Counts decide here, not milliseconds: several runs shared four cores, so `load1` lay between 1 and 14 while I measured; `thread_factor` is quoted beside each number and the timing findings were weighed on call counts and ratios.

Totals: verified 685, weakened 234, refuted 43, unreproduced 3, merged 47 of 1012.

## How it was measured

- Trees: a private copy of the baseline without the macOS `._*.py` files its archive carries. Those files make every harness that globs `*.py` stop with a UnicodeDecodeError (met in D12-s1-74, D10-s2-71, D7-s3-72).
- A double was joined only after the canonical finding's correction stood on disk in a tree of its own and the other finding's unchanged command moved there (`mt.py`, `specs*.json`).
- Where the file reader of this seat refused inline reading, helpers located code and condensed the votes; no helper measured or judged.
- For the refuted findings the finder's number was taken again and then the question whether production reaches that state: with the verifier's own script where its branch holds one (`jV`), else with my probes (`harness/probes.py`, `probes2.py`, `theme_browser.cjs`).

## Doubles joined

| merged | into | its own harness, before -> after the one correction |
|---|---|---|
| D0-s2-74 | D0-s1-71 | 1.4109 sek_eq -> 0.0000 (`contin`) |
| D1-s1-79 | D1-s3-80 | 1 unreaped -> 0 (`reap`) |
| D1-s2-73 | D1-s2-03 | 22.5 C -> 0.0 (`valvetarget`) |
| D12-s1-02 | D12-s2-78 | 8 houses -> 0 (`dhwoffrepair`) |
| D12-s2-74 | D12-s2-03 | 0 rows -> 192 (`tibber`) |
| D12-s2-76 | D12-s1-73 | 3 fields -> 0 (`objaxes`) |
| D14-s3-05 | D14-s2-01 | 13 seams and the plant accepted -> 11 and the plant refused (`ratchet`) |
| D16-s1-07 | D16-s2-76 | 4 writes -> 0 (`unavail2`) |
| D16-s1-71 | D16-s2-76 | 1 write -> 0 (`unavail2`) |
| D16-s1-73 | D16-s1-03 | 40 C -> 50 (`boostceil`) |
| D16-s1-74 | D16-s1-01 | 50 C -> 30 (`idle`) |
| D16-s2-73 | D16-s2-02 | 66 ticks -> 0 (`supplyhalf`) |
| D16-s3-05 | D16-s1-05 | 0 events -> 2294 (`readhook`) |
| D16-s3-72 | D16-s3-03 | 2 slots -> 0 (`heldback`) |
| D16-s3-73 | D16-s3-02 | 1 silent slot left -> 0 (`releaserow`) |
| D16-s3-77 | D16-s2-76 | 3 -> 0 (`unavail2`) |
| D17-s2-72 | D12-s3-73 | 2 keys -> 0 (`woodprobe`) |
| D2-s1-75 | D12-s3-01 | 3.0 kW to the slab -> 0.0 (`unplanned`) |
| D2-s4-03 | D2-s4-74 | 2.042 -> 1.0 (`swapped`) |
| D4-s1-03 | D4-s3-10 | 0 picker elements -> 1 (`unfold`) |
| D4-s2-01 | D17-s3-05 | 0/12 delivered -> 12/12 (`quiet`) |
| D4-s2-71 | D4-s2-08 | 12 references -> 11 (the English text alone) (`page`) |
| D4-s2-72 | D4-s2-07 | 30 slots -> 29 (one of its strings, in one language) (`splice3`) |
| D4-s3-02 | D4-s1-02 | 99 points and 16 AM/PM texts -> 93 and 0 (`locale`) |
| D4-s3-05 | D4-s1-04 | 4 nouns -> 0 (`covers`) |
| D4-s3-74 | D4-s3-09 | 6 mismatches -> 0 (`pct`) |
| D5-s2-68 | D6-s10-02 | 1 sentence -> 0 (`archline`) |
| D5-s3-12 | D6-s5-01 | 1 sentence -> 0 (`converts`) |
| D6-s2-06 | D17-s3-06 | 2 messages -> 1 (`manualnote`) |
| D6-s8-03 | D6-s2-02 | 30 black boxes -> 0 (`svg`) |
| D7-s1-71 | D7-s1-01 | 9 reads -> 6 (`reach`) |
| D7-s2-71 | D7-s2-01 | 15.0 % bias -> 0.0 (`toldwind`) |
| D7-s3-06 | D2-s2-01 | 372 points -> 0 (`defrost`) |
| D7-s3-73 | D7-s1-03 | 2 fields -> 0 (`deadreads`) |
| D7-s3-74 | D7-s1-03 | 1 attribute -> 0 (`deadreads`) |
| D7-s4-73 | D7-s4-01 | 3 copies -> 0 (`patchA2`) |
| D7-s4-75 | D7-s4-04 | 2 imports of _pin_is_free -> 0 (the name is gone; its harness stops on that) (`patchC`) |
| D7-s4-77 | D7-s4-02 | 97 copies -> 28 (`patchB2`) |
| D8-s1-71 | D8-s1-04 | 0.87 -> 0.00 (`cop`) |
| D8-s2-73 | D8-s2-01 | 17 strings -> 1 (`floorwords`) |
| D8-s2-74 | D8-s2-01 | 9 cells -> 1 (`floorwords`) |
| D8-s3-71 | D8-s1-04 | 3 mismatches -> 0 (`cop`) |
| D8-s3-73 | D8-s1-73 | 26.25 a month -> 0.00 (`gap45`) |
| D8-s3-78 | D8-s3-02 | 3 sensors -> 0 (`cardids`) |
| D9-s1-71 | D9-s1-02 | 711936 flow calls -> 135936 (small tank; 398 to 35 Pi s) (`substeps`) |
| D9-s1-72 | D9-s1-03 | 340.8 Pi s -> 70.2 (`stops`) |
| D9-s1-73 | D9-s1-01 | 27000 name comparisons -> 0 (`prefill`) |

Looked at and kept apart, with the number that says so:

- D1-s3-77 and D1-s3-86: fourteen guards and two others, no line in common. One class.
- D1-s1-01 and D1-s1-73: with the dropped refresh repaired, D1-s1-01 goes 2 to 0 and D1-s1-73 stays at 4.
- D12-s2-03 and D1-s3-71: the multi-home correction leaves 6 of the 7 malformed shapes raising.
- D17-s1-02 and D16-s1-79: one line of code, two clauses. The correction for the first (0 to 22 pauses) leaves the second at 1.
- D16-s1-05 and D16-s1-04, D16-s2-03: the import-order repair leaves 282 cells that no run can witness.
- D4-s3-07 and D4-s3-73: the width cap repairs the large end and makes the small end worse (130 to 156 texts under 12 px).
- D4-s2-06 and D17-s3-06: the repeat half goes 4 to 1, the false sentence about heating stays 1 of 1.
- D14-s3-73 and D8-s1-73: repairing the `or 45.0` line leaves D14-s3-73 at 30.
- D5-s1-08 and D6-s1-01, D5-s1-07 and D6-s6-01, D5-s1-06 and D5-s2-02: same passages in part. Changing the sentence moves only one of the two harnesses (D5-s2-02: 12 to 11), so no number joins them.
- D0-s1-01, D0-s2-01 and D0-s3-01: three ways to a dearer hot-water plan (rounding up, peak top-ups, repair stage). The perturbations are different inputs; one class.
- D2-s2-74 and D2-s2-75, D16-s2-01, D16-s2-04 and D16-s2-74, D16-s3-04 and D16-s3-75, D16-s3-01 and D16-s3-74, D13-s1-03 and D14-s1-04: same mechanism at different sites. One class each, no double.

## D2

verified 15, weakened 13, refuted 8, merged 2, unreproduced 1.

Measured by hand:

- **D2-s1-71** weakened(medium), votes weaken/medium: negative_store_kw=5.0000 kW; load1 0.23, thread_factor 0.9999. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h71_series_lift.py` 5.0 kW into the buffer with the store under the return, 0.0 with it at 35 C. Limited to a second source that is capped and a tank below the emitter return; the vote bounds the room error at 0.48 K, so medium.
- **D2-s1-72** verified(medium), votes verify/medium: max_buffer_gap_k=2.7951 K; load1 15.98, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h72_combi_store_below.py` Taken by hand: claimed 2.7951 K, got max_buffer_gap_k=2.7951 K; the perturbation gives 0.0000. The vote agrees and sets medium.
- **D2-s1-74** refuted(none), votes refute/low: attributed_space_kw=3.0000 kW; load1 0.81, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h74_undated_switchback.py` 3.0 kW needs mode_changed_at None on a live transition. pump_signals.py dates every live mode from last_changed, which Home Assistant always sets, and a source that is not live gives no duty. Not reachable.
- **D2-s2-74** verified(medium), votes verify/medium: dhw_55_ratio=1.6098 ratio; load1 12.63, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_74_max_pump_rise_lift.py` Taken by hand: claimed 1.6098 ratio, got dhw_55_ratio=1.6098 ratio; the perturbation gives 1.0. The vote agrees and sets medium.
- **D2-s2-76** unreproduced(low), votes weaken/low: 0.0000 kW (perturbed 0.0000); load1 0.81, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_76_capacity_envelope_defrost.py` Taken three times in two trees: the harness prints 0.0000 kW before and after its perturbation (claimed 1.1182), so it is void. The vote reached 1.4820 kW by another route, a lead for a new harness, not this number.
- **D2-s3-73** refuted(none), votes refute/none: 0.0 (perturbed -0.627); own probe: price paid unclamped -0.000, clamped -0.151; load1 0.99, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_neg_extend_clamp.py` The clamp serves the plan: on negative-mean days the unclamped guess is mirrored (correlation -0.98), and the six hours it calls cheapest cost -0.000 against -0.151 for the clamped one (best possible -0.326). Its plain error is a little lower (0.159 against 0.197), but ranking is what a plan uses.
- **D2-s3-75** refuted(none), votes refute/none: 50.746 ratio; largest plan change 0.0 over 6 golden scenarios; load1 0.99, thread_factor 1.0043. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m4_shortfall_scale.py` The factor 50.7 reproduces as arithmetic but changes no plan: with the +1.0 removed, no hot-water series of six golden scenarios moves (0.0). Booked nowhere as money.
- **D2-s4-01** verified(high), votes verify/high: power.plain.amplification_mean_min_max_dropbest=11.67/4.46/23.26/8.78 ratio; load1 0.99, thread_factor 1.081. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/cop_walk.py` 23.26 at an ask-to-meter gain of 0.98 and 0.00 at gain 1; the null (heat meter) reads 1.00. The learned COP scale runs to its clamp on a power-commanded pump with a power meter and no heat meter, on every solve, and nothing stops it. High stands.
- **D2-s4-05** refuted(none), votes refute/none: direct call nan; through the store 0.3; load1 4.46, thread_factor 1.0. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/clamps.py` NaN is published only when the learner is called directly. Through the store the same value is scrubbed and the default 0.3 C/h is used (own run of five stored forms). No disk or snapshot path reaches it.
- **D2-s4-72** refuted(none), votes refute/none: 0.0098 (perturbed 0.2962); in a fit 1.017, admission changed 0 of 8; load1 4.46, thread_factor 1.000. `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_sysid_bias.py` The 0.0098 is one term alone. In a fit with the same blip the half-width ratio is 1.017 (0.995 with noise) and 0 of 8 fits change admission.
- **D2-s4-76** refuted(none), votes refute/none: 0.3367 kWh (perturbed 0.0), on a state no path builds; load1 4.34, thread_factor 1.000. `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_tank_fall.py` 0.3367 kWh needs a freeze that began in a past interval and reads clear now; no path gives the held fall such a start. The argument is redundant, not harmful.
- **D2-s4-77** refuted(none), votes refute/none: metered (perturbed commanded); replayed draw 3.0 kW on both; load1 4.34, thread_factor 1.000. `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_power_source.py` Both installs replay 3.0 kW from the sensor, so the label metered names what the replay reads. No wrong figure follows.
- **D2-s4-78** refuted(none), votes weaken/none: direct call nan; through the store 0.3; load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_learner_clamps.py` NaN is published only when the learner is called directly. Through the store the same value is scrubbed and the default 0.3 C/h is used (own run of five stored forms). No disk or snapshot path reaches it.

## D16

verified 15, weakened 15, merged 9, refuted 1.

Measured by hand:

- **D16-s1-72** refuted(none), votes refute/low: 60 C (perturbed 65); 27 of 256 uncredited, 27 with notice, 0 silent; load1 11.55, thread_factor 1.0000. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_findings.py` 60 C for a 62 C setting on a 5 C step reproduces, and every one of the 27 uncredited combinations of 256 raises the notice that asks for a reachable temperature; the configuration page gives this example. Chosen behaviour: a cycle never heats above the set value.
- **D16-s2-71** weakened(medium), votes weaken/medium: step10_mean_err_kw=0.960 kW; load1 11.75, thread_factor 1.0000. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/roun` +0.96 kW at a 1.0 C step, 0.08 at 0.1 C; 0.164 with the floor of the clamp off. The pump runs above its planned partial draw until the next solve. Costs energy, not comfort: medium.
- **D16-s2-72** weakened(medium), votes weaken/medium: wrong_supply_on_base=5 count; load1 12.47, thread_factor 0.9999. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/roun` 5 of 5 cells keep the supply on in a hot-water-only step above the start hysteresis; 0 with both edits, 1 with either alone. The house is heated unplanned: medium.
- **D16-s2-75** weakened(low), votes weaken/low: offset_drift_unavail_k=0.8400 K; load1 12.75, thread_factor 1.0001. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/roun` 0.84 K reproduces, but the control with the entity available reads the same 0.84 K, so the number does not isolate the outage. What is left is a recorded set-point that was never delivered, healed after recovery.
- **D16-s2-76** weakened(low), votes weaken/low: unavail_writes_made=2 count; load1 13.09, thread_factor 1.0000. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/roun` 2 writes to unavailable entities, 0 with both guarded. Only the supply switch half is reachable (write_mode has one caller, behind a live cooling reading). The record is wrong; no minute of heating changes.
- **D16-s3-71** weakened(medium), votes weaken/medium: unrestored_row_slots=2 count; load1 13.4, thread_factor 0.9998. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f71_deferred_row_fault_hold.py` 2 slots stay unrestored when the entry is reloaded with a fault latched, 0 with the latch cleared. Needs a fault and a duty change together: medium.
- **D16-s3-76** weakened(low), votes weaken/low: mode_off_row_still_armed=0 flag; load1 13.4, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f76_mode_unavail_disarms_row.py` 0 restores with the select unavailable, 1 with it available. An unavailable select that keeps its options heals; only an absent one disarms the row, hence low.

## D0

verified 7, weakened 5, refuted 2, merged 1.

Measured by hand:

- **D0-s3-73** refuted(none), votes refute/none: 0.28655 SEK/day; with the shared limit 0.00625 mean, winners over the limit 4 of 4; load1 8.36, thread_factor 1.0002. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/finding_closed_loop_regret.py` 0.28655 reproduces, and so does its cause: all 4 winning schedules exceed the pump limit that the oracle checks per channel only. With the shared limit the 40-cell mean is 0.00625 and the flat null 0. The executed plan breaks no limit. The fault is in the oracle (lead).
- **D0-s2-01** verified(low), votes verify/low: dhw_gap[winter_extreme/winter_mild/two-zone/dhw/plain/24h]=1.0200 SEK dE=1.020 of 44.1 ste; load1 9.58, thread_factor 1.001. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/dhwmove.py --cells winter_extreme/winter_mild/two-zone/dhw/plain/24h` Taken by hand: claimed 1.02 SEK per 24 h plan, got dhw_gap[winter_extreme/winter_mild/two-zone/dhw/plain/24h]=1.0200 SEK dE=1.020 o; the perturbation gives 0.0000 (--price flat, same cell); the null control holds. The vote agrees and sets low.
- **D0-s2-71** weakened(low), votes weaken/low: max_gap_obj=0.560968 sek_eq; load1 10.22, thread_factor 1.0842. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f1_hold_schedule_coupling.py --mode open-6h --out $TMPDIR/f1_hold_6h_clean.jsonl` 0.560968 reproduces at a 6 h horizon, which no setting offers. At the product's 24 h the vote measures 0.09 to 0.51 SEK-eq a day on smart-write storage with a start price.
- **D0-s2-72** verified(low), votes verify/low: max_gap_obj=0.096120 sek_eq; load1 9.11, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f2_commit_zero_floor.py --mode open --profiles winter_typical,winter_extreme,winter_narrow,winter_mode` Taken by hand: claimed 0.09612 sek_eq, got max_gap_obj=0.096120 sek_eq; the perturbation gives 0.000000 (zero candidate installed as production: all 20 rows); the null control holds. The vote agrees and sets low.
- **D0-s2-73** refuted(none), votes refute/low: 0.040478 sek_eq; stage alone +0.0010 / -0.0052; load1 11.17, thread_factor 1.0002. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f3_run_bounds_dhw_headroom.py --quick --out $TMPDIR/f3_quick.jsonl` 0.040478 on the cited cell comes from the later stage changing to another plan. Held to the stage itself the best gain in my run is 0.001 SEK-eq and losses are as large: no cost to remove.
- **D0-s1-01** weakened(low), votes weaken/low: dhw_gain[winter_extreme/winter_mild/single-zone/dhw/plain/24h]=1.2489 SEK (parity_ok=True,; load1 21.14, thread_factor 1.003. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/dhw_dp.py --out $(mktemp -d) --cells winter_extreme/winter_mild/single-zone/dhw/plain/24h` Vote weighed: What does the house do wrong, how often, what stops it: on most priced days the 24 h plan holds blocks that a cheaper equal-comfort plan drops or moves
- **D0-s1-02** verified(low), votes verify/low: starts_gap[winter_narrow/winter_cold/two-zone/dhw/valve-storage/24h]=0.8296 score (parity_; load1 20.73, thread_factor 1.000. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/race.py --out $(mktemp -d) --cells winter_narrow/winter_cold/two-zone/dhw/valve-storage/2` Taken by hand: claimed 0.8296 production ranking score, got starts_gap[winter_narrow/winter_cold/two-zone/dhw/valve-storage/24h]=0.8296 scor; the perturbation gives 3.6604; the null control holds. The vote agrees and sets low.
- **D0-s1-71** verified(medium), votes verify/medium: max_gap_non_flat=1.068326 SEK; load1 20.37, thread_factor 1.0001. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f1_dhw_twozone_continuation.py` Taken by hand: claimed 1.068326 SEK, got max_gap_non_flat=1.068326 SEK; the perturbation gives 0.000000; the null control holds. The vote agrees and sets medium.
- **D0-s1-72** weakened(low), votes weaken/low: max_gap_non_flat=1.955966 SEK; load1 20.75, thread_factor 1.0001. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f2_resolved_candidates_cap.py` Vote weighed: What does the house do wrong, how often, what stops it: the path runs only where a start has a price or the pump cannot modulate. Shipped cycling cost is 0, so the setting an on/off pump meets is a start price of 0.1
- **D0-s1-73** verified(low), votes verify/low: max_score_distortion_abs=55906.629266 SEK; load1 19.38, thread_factor 1.0005. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f3_unclipped_pin_start_ranking.py` Taken by hand: claimed 55906.629266 SEK, got max_score_distortion_abs=55906.629266 SEK; the perturbation gives 0.0; the null control holds. The vote agrees and sets low.
- **D0-s1-74** verified(medium), votes verify/medium: max_gap_non_flat=2.956378 SEK; load1 18.37, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f4_peak_tariff_hinge.py` Taken by hand: claimed 2.956378 SEK, got max_gap_non_flat=2.956378 SEK; the perturbation gives 0.000000; the null control holds. The vote agrees and sets medium.

## D8

verified 7, weakened 6, merged 6, refuted 6.

Measured by hand:

- **D8-s1-01** weakened(medium), votes weaken/medium: expired_published=576 count; load1 4.23, thread_factor 1.022. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/stale_plan.py` 576 of 960 publications show an expired plan in Off, Boost and Comfort; 0 when the payload follows plan_stale; 0 in auto. The stale mark exists elsewhere on the card and no money or comfort moves: medium.
- **D8-s1-72** refuted(none), votes refute/low: 4 (perturbed 0), 0 against the documented meaning; load1 5.53, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/h72_blocked_heat_pump_on.py` 4 disagreements reproduce against the finding's own reading. docs/heat-curve.md defines heat_pump_on as supply enabled, and a block of one channel keeps the supply on by design, so the value is right.
- **D8-s1-75** weakened(low), votes verify/medium: 46 (perturbed 0); load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/h75_flat_price_cheap_reason.py` 46 of 47 steps labelled cheap on a flat price. Only the reason shown is wrong; schedule and cost are untouched, so low rather than the voted medium.
- **D8-s2-71** refuted(none), votes refute/low: 13 (perturbed 0); out of place in 0 of 6 languages; load1 5.53, thread_factor 1.0002. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s2-twin/h_heat_family_splits.py` Sorted by full name the climate entity is first in 6 of 6 languages, so no row of the family is split. The 13 count a missing declaration, not an order.
- **D8-s3-74** refuted(none), votes refute/none: 6 (perturbed 0); bad states passed by the reader 0 of 11; load1 5.53, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_raw_float.py` Of eleven bad states (booleans, nan, inf, text, 1e999) the input reader passes none, so nothing malformed reaches the six casts.
- **D8-s3-75** refuted(none), votes refute/none: 1 (perturbed 0), on a payload the coordinator does not build; load1 5.73, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_matrix.py --check-determinism` The view behind the sensor is emptied when hot water is off, and the option reloads the entry. The 1 comes from data written into the payload after the cycle.
- **D8-s3-77** refuted(none), votes refute/none: 5 (perturbed 0); load1 5.73, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_matrix.py --check-determinism` Opt-in by decision: the documentation states disabled by default, and the gate names the exceptions. The perturbation makes the other metric of the same harness worse.
- **D8-s3-79** refuted(none), votes refute/none: 1 (perturbed 0); load1 5.73, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_matrix.py --check-determinism` The metric is a text search that one comment line turns to 0. It names no fault that the suite misses: a proposal, not a defect.

## D12

verified 14, weakened 8, merged 3, refuted 2.

Measured by hand:

- **D12-s1-74** refuted(none), votes refute/low: 11 of 159 (perturbed 0) on a bare import; load1 11.13, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/h74_ha2026_mqtt_import.py` 11 of 159 modules fail on a bare import. mqtt stands in the manifest's after_dependencies, so the loader installs its requirement before the import; the vote counts 0 of 159 through the real loader.
- **D12-s2-01** weakened(medium), votes weaken/medium: saving_equal_energy_mean=-27.91 %; load1 11.28, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/saturated.py` -27.91 % mean over equal-energy cells, 0 to 1.5 % with the measured start. The figure misleads, the heating does not change: medium.
- **D12-s2-04** verified(high), votes verify/high: two_kinds_unplanned=20 count of 30; load1 11.55, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/emitters_multi.py` 20 of 30 installs get no plan, 0 of 18 with one emitter kind a floor, 0 of 3 controls. The house is not controlled at all until the owner changes the layout. High stands.
- **D12-s2-75** refuted(none), votes refute/low: 6 (perturbed 2), on a stub value; load1 11.55, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h75_open_meteo_coords.py` 6 requests with a NaN latitude reproduce in the stub. Home Assistant's own selector and core settings refuse nan, 999 and None (vote, on the 2026.12.4 package; not re-run here, its validator is not on this box).
- **D12-s3-71** weakened(low), votes weaken/low: baseline_failing_checks=9 count; load1 11.55, thread_factor 1.0011. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/h71_on_off_freq_writes.py` 9 failing checks, 0 perturbed. Only an entry stored before the page refusals reaches it, and no wrong write follows: low.

## D17

weakened 13, verified 11, merged 1.

Measured by hand:

- **D17-s1-01** weakened(medium), votes weaken/medium: pump_dhw_kwh_off=5.58 kWh; load1 12.08, thread_factor 1.006. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/k_hybrid_dhw.py` 5.58 kWh of hot water stay on the pump with the option on and with it off. The option does nothing for the plan; the tank is heated either way: medium.
- **D17-s1-73** weakened(medium), votes weaken/medium: tp_sees_dhw_false_cop_samples=3 count; load1 12.08, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_heat_meter_sees_dhw_thermal_power.py` 3 COP samples on hot-water runs the owner said the meter does not see, 0 with the run refused. Needs a duty-only pump with no mode entity: medium.
- **D17-s2-01** weakened(medium), votes weaken/medium: two_zone_38C_kwh=0.00 kWh; load1 11.84, thread_factor 2.905. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/loop_return.py` 0.00 kWh planned with the radiator loop's sensor at 38 C, 16.43 with the fix, 16.54 without the sensor. One plan at a frozen reading; the closed loop evens it out (vote): medium.
- **D17-s2-71** weakened(low), votes weaken/low: wrong_unit_suggestions=4 count; load1 10.89, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f71_unit_scale.py` 4 wrong suggestions, 0 with the units declared. The form's own range refuses such values, so a suggestion is lost and nothing wrong is stored: low.
- **D17-s2-73** verified(low), votes verify/low: disabled_dhw_refusals=2 count; load1 13.27, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f73_dhw_disabled_validation.py` Taken by hand: claimed 2 count, got disabled_dhw_refusals=2 count; the perturbation gives 0 count. The vote agrees and sets low.
- **D17-s3-03** weakened(medium), votes weaken/medium: f3_booked_energy=10.0 kWh; load1 10.89, thread_factor 1.001. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F3` 10.0 kWh and 10.0 SEK booked with 0 pump writes; 0.0 when the overlay leaves the action alone. A power meter or the 8 h limit ends it: medium.
- **D17-s3-05** verified(medium), votes verify/medium: f5_receipts_fired_not_delivered=3 count; load1 12.63, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F5` Taken by hand: claimed 3 count, got f5_receipts_fired_not_delivered=3 count; the perturbation gives 0; the null control holds. The vote agrees and sets medium.
- **D17-s3-71** weakened(low), votes weaken/low: f71_dhw_floor_base=2 count; load1 9.56, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h6_finding_probes.py` 2 blocks held off by the 45 C default, 0 without it. Only the first cycles after a start, until the tank is read: low.

## D1

weakened 23, verified 10, refuted 6, merged 2.

Measured by hand:

- **D1-s1-71** refuted(none), votes refute/none: 3 on a hand-made change; production writers during the await 0; load1 9.56, thread_factor 1.243. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_sysid_clobber.py` 3 clobbered fields reproduce on an experiment the harness changes itself. In production the other writers run inside the same serial cycle or at setup, so none runs during the await.
- **D1-s1-72** weakened(low), votes weaken/low: race_failures=2 count; load1 9.56, thread_factor 1.504. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_room_history_race.py` 2 failures when the live History is handed to a thread. In production it needs a press within the milliseconds of a report and spoils one diagnostics text: low.
- **D1-s1-73** weakened(low), votes weaken/low: unguarded_seams=4 count; load1 9.56, thread_factor 1.080. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_post_solve_mode_and_unload.py` 4 unguarded seams count. Only the experiment seam gives a wrong command (D1-s1-01); with that one repaired the count stays 4, so the two are not doubles.
- **D1-s1-76** refuted(none), votes refute/none: 1 on a stand-in that is already released; load1 9.43, thread_factor 1.024. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m1_leaks_and_races.py` The leak needs arm() to run after the release. Its one caller (coordinator.py:5270) is a step of the cycle that the unload cancels.
- **D1-s1-77** refuted(none), votes refute/none: 1 on a direct call; cancelled handles that ran 0 of 400; load1 9.43, thread_factor 1.025. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m1_leaks_and_races.py` asyncio never runs a cancelled handle, even one already queued: 0 of 400 in my probe, and the release cancels the timer.
- **D1-s2-71** weakened(low), votes weaken/low: clobbered_savers=10 count; load1 9.43, thread_factor 1.000. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D1/s2-twin/h_m2_races.py` 10 savers, 8 perturbed: the perturbation repairs two of them, so the direction holds. No ordinary start reaches it: low.
- **D1-s2-75** refuted(none), votes refute/low: 2 (perturbed 1) under a frozen clock; difference 0.0 s; load1 9.43, thread_factor 1.000. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D1/s2-twin/h_m3_staleness.py` dt_util and the reader's default are the same UTC clock: 0.0 s apart. They differ only under a frozen test clock.
- **D1-s3-01** weakened(medium), votes weaken/medium: held_then[temp none] fix=0: worst_outdoor_error=17.01 K mean=12.35 K stale=None warn=0; load1 9.43, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/weather_unusable.py` 17.01 K worst outdoor error with the reply accepted as fresh. Healed by the next good reply; the vote puts the room at 0.6 to 0.7 K colder: medium.
- **D1-s3-75** weakened(medium), votes weaken/medium: admitted_implausible=1 count; load1 9.32, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_pv_unbounded.py` 1e308 W admitted, 1e305 kW of surplus; 0 with a bound. Needs an absurd sensor value and no declared peak, which is the default: medium.
- **D1-s3-81** refuted(none), votes refute/low: 0 (perturbed 1); load1 9.32, thread_factor 1.003. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_solar_latch.py` 0 warnings the second time, 1 perturbed. A changed location option reloads the entry and makes a new latch, so bad, good, bad cannot happen on one coordinator.
- **D1-s3-84** refuted(none), votes refute/low: 0 (perturbed 1); production sites with another horizon 0; load1 9.32, thread_factor 1.759. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_lockstep_wait.py` The lanes that stall exist only at horizons the product does not set: 0 production sites pass another horizon, 0 option fields offer one.
- **D1-s3-86** weakened(low), votes weaken/low: overflow_crashes=7 count; load1 13.47, thread_factor 0.998. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_rem_overflow.py` Vote weighed: The inputs are not read from outside: plan_promise gets the solver's own numbers and the published prices, internal_gains_at gets a clock hour or the solver's step hours. Same mechanism as D1-s3-77, two further sites of it.

## D9

weakened 11, verified 7, merged 3, refuted 2.

Measured by hand:

- **D9-s1-04** weakened(low), votes weaken/low: 189.36 Pi s; optimize_per_cycle_max 2; 13 of 17 cycles over B1 (perturbed 116.09 Pi s, optimize_per_cycle_max 1, 12 of 17 over B1); load1 13.27, thread_factor 1.00012. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/cycle_cost.py --fixture owner --cycles 16` 13 of 17 cycles over the budget here, 12 claimed; the main solve is the breach, not the tile, and tiles are off by default.
- **D9-s1-74** refuted(none), votes refute/low: sleep_1ms_worst_max_gap_ms=132.90 ms; load1 10.63, thread_factor 1.0283. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1-twin/gil_hold.py --repeats 2 --only winter_single_dhw,winter_two_zone_dhw,wood_coil,dhw_build_store_program` 135 ms needs the thread. In production the call goes to the worker process first and a thread serves only as the named fallback; the vote measures 5.9 ms as the longest gap there.
- **D9-s1-75** weakened(low), votes weaken/low: 157.19 ms loop thread CPU; 576000 iterations (perturbed 1x 24h 57600 iters 16.41 ms -> 10x 576000 iters 157.19 ms; 4); load1 11.43, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1-twin/open_meteo_scan.py --perturb scale_10x` Vote weighed: 1) The arms over B3 are not reachable: the request is fixed at 15-minute and hourly data for 3 days, so a 10x series cannot arrive. 2) The 48 h arm is not either: horizon_hours is 24.0 and no option writes it
- **D9-s1-77** weakened(medium), votes weaken/medium: 40013.75 ms; msm 3, lbf 47, sse 100491, valved 771264, cap_repair_solves 2 (perturbed cold null msm 1, lbf 15, sse 39718, valved 182016, cap solve); load1 11.43, thread_factor 1.0001. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1-twin/unreached_solves.py --perturb cap_repair_35l` Vote weighed: 1) Is the cost the tracer's? No: untraced 375 Pi s against 462 traced, the same 521,472 flow calls. 2) The cause is not
- **D9-s2-71** weakened(low), votes weaken/low: rec_attrs_compact=33724 B; load1 15.07, thread_factor 1.0070. `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round13/D9/s2-twin/h_payload.py --mode full --months 24 --rooms 32 --stale-inputs` Vote weighed: 1) No budget is broken, as the finding itself says. 2) The recording is deliberate: the sensor's own comment keeps the months so that history has them, while three sibling attributes are excluded.
- **D9-s2-72** refuted(none), votes refute/low: 122.39 MiB ru_maxrss (baseline 106.34, attributable 16.05) (perturbed 113.05 MiB, attributable 6.66 MiB); load1 11.8, thread_factor 1.0003. `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round13/D9/s2-twin/h_rss.py --mode coord --fixture owner --cycles 2` Ruled out because: 1) The finder's command reads 127,304 KiB = 124.3 MiB here, under the limit it is said to break; its stated tolerance of 5 MiB spans the limit. 2) Its no-solve null already reads 119.5 MiB
- **D9-s3-01** verified(medium), votes verify/medium: sampled[zones]=0 count; load1 11.77, thread_factor 1.0001. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/shape_2x.py` Taken by hand: claimed 0 sweep scenarios with zone groups (of 55), got sampled[zones]=0 count; the perturbation gives --add: sampled[zones] 0 to 1, flags[zones] 0 to 1; the null control holds. The vote agrees and sets medium.
- **D9-s3-71** weakened(low), votes weaken/low: host_worst_label=winter/1z/space/valve-hybrid label; load1 9.44, thread_factor 1.00003. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s3-twin/m2_stress_inject.py` Vote weighed: ['What the house does wrong: nothing. How often: never today. What stops it: nothing needs stopping; the claim is about a slowdown nobody has written.', 'So high does not hold: no wrong heating

## D4

verified 17, weakened 15, merged 7, refuted 1.

Measured by hand:

- **D4-s1-02** verified(medium), votes verify/medium: 1115 (perturbed tile: 500; clock: ampm_24 313 to 0); load1 3.21, thread_factor 1. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/copy.mjs` Taken by hand: claimed 1115 texts (223 in each of 5 languages); ampm, got 1115 (perturbed tile: 500; clock: ampm_24 313 to 0); the perturbation gives tile: 500; clock: ampm_24 313 to 0. The vote agrees and sets medium.
- **D4-s1-71** weakened(medium), votes weaken/medium: 765.8 (perturbed 0); load1 10.83, thread_factor 1.0. `node dev/audit/rounds/round13/D4/s1-twin/advisor_unpriced_overflow.mjs` Vote weighed: Real, and the ranking is not contrived: an install with nothing optional wired lists 2 unpriced rows, one with hot water 3. 12 of 12 second rows are cut at 375 and 768 px in every language; the first row 0 (null control)
- **D4-s1-72** weakened(low), votes weaken/low: violations_fine=4 count; load1 11.02, thread_factor 1.0. `node dev/audit/rounds/round13/D4/s1-twin/html_target_floor_gaps.mjs` Vote weighed: Count exact: my sweep of 56 controls finds the same four and no fifth, fine and touch. The chip is 22.0 px in Roboto (23 here in the fallback font); three of the four (the wood inputs) also fail the 2.5.8 spacing exception
- **D4-s1-74** weakened(low), votes weaken/low: 100.4 (perturbed 0); load1 11.02, thread_factor 1.0. `node dev/audit/rounds/round13/D4/s1-twin/wi_field_overflow.mjs` Vote weighed: The count of languages is a font artefact: 5 on the finder's box, 6 on this one, 3 (fi 73, da 54, de 11 px) with the font Home Assistant ships; en, nb and sv fit. The defect stands in those three
- **D4-s2-77** refuted(none), votes refute/low: 175 (perturbed 0); JSON.stringify(NaN) is null; load1 10.45, thread_factor 1.0000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_nan_numeric_stub.py` 175 fields accept NaN in the stub and, by the same comparison, in the real selector, so the stub does not diverge. A browser sends null for NaN and the JSON parser refuses the word: no flow receives it.
- **D4-s3-01** weakened(medium), votes weaken/medium: tooltip_eur_worst_error=42.9 %; load1 10.45, thread_factor 1. `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs` Vote weighed: ['HIGH test. What does the house do wrong: nothing, the optimizer and the plan use the exact price; only the hover text is rounded. How often: every hover in a euro home, 48 of 72 steps off by over 5 %.
- **D4-s3-03** weakened(low), votes weaken/low: legend_gap_max=96.1 px; load1 11.86, thread_factor 1. `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs` Vote weighed: ["The claim says both swatches are 72 to 96 px off in 36 of 36 cells. The finder's metric keeps only the maximum of each cell. Per label, only 'promised' is off (18 of 36); 'measured' sits at 6.0 px.
- **D4-s3-04** verified(low), votes verify/low: bar_start_spread_max=7.2 px; load1 11.13, thread_factor 1. `NODE_PATH=$HOME/pwlane/node_modules PLAYWRIGHT_BROWSERS_PATH=$HOME/.cache/pw-browsers HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/findings.mjs` Taken by hand: claimed 7.2 px, got bar_start_spread_max=7.2 px; the perturbation gives 0.0; the null control holds. The vote agrees and sets low.
- **D4-s3-10** weakened(low), votes weaken/low: 2 (perturbed 0 with both flags; --unfold alone 1, --live-svg alone 1); load1 n/a, thread_factor n/a. `HPO_PLANDATA=<plan.json> node dev/audit/rounds/round13/D4/s3/drift_reach.mjs` 2 of 10 gate states render nothing they name; the picker state renders once its fold is opened (2 to 1). A mutant that labels the hot-water add button as heating passes tests/card.mjs too (rc 0, own run), so no suite of the two sees that menu. A gap of the tests, nothing a household meets: low.
- **D4-s3-71** verified(medium), votes verify/medium: 2.39 ratio (2.61 the other way; matched 6.54 and 7.13); load1 n/a, thread_factor n/a. `HPO_PLANDATA=$TMPDIR/plandata.json node dev/audit/rounds/round13/D4/s3-twin/m3_theme_contrast.mjs` Taken in Chromium on the mounted card: 2.61:1 with dark variables and darkMode false, 2.39:1 the other way round, 7.13 and 6.54 when they agree.

## D10

verified 12, weakened 6, refuted 1, unreproduced 1.

Measured by hand:

- **D10-s1-73** refuted(none), votes refute/low: 1 misplaced by the rule text, 0 read differences; load1 12.35, thread_factor 1.0000. `PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 dev/audit/rounds/round13/D10/s1-twin/bronze_silver_checks.py` The options page edits price_entity, 0 keys stand in both places and 0 reads differ by place: options is the right store. Moving it would create the fault of the class.
- **D10-s2-71** weakened(low), votes weaken/low: 35 sites; notices overwritten 1 (perturbed 0); load1 12.35, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_repair_issues.py` 35 bare ids; the perturbation moves the consequence (notices overwritten 1 to 0), not the site count. 35 counts a shape, one overwritten notice is the fault, and only with two heat pumps.
- **D10-s2-76** unreproduced(low), votes unresolved/low: not obtained; load1 12.08, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_docs_examples.py` The linked topic cannot be read from this box (host refused), by the rerun and the vote neither. No number, no verdict.

## D14

weakened 16, verified 12, refuted 3, unreproduced 1, merged 1.

Measured by hand:

- **D14-s2-01** verified(low), votes verify/low: recorded_slack=13 seams; load1 7.3, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ratchet_slack.py` Taken by hand: claimed 13 seams, got recorded_slack=13 seams; the perturbation gives 0.0; the null control holds. The vote agrees and sets low.
- **D14-s2-02** verified(low), votes verify/low: pause_cancels=1 count; load1 7.3, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/livehead_pause_blind.py` Taken by hand: claimed 1 misread cancels of 1, got pause_cancels=1 count; the perturbation gives 0.0; the null control holds. The vote agrees and sets low.
- **D14-s2-03** verified(low), votes verify/low: missed_by_gate=2 count; load1 7.3, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/step_grid_card_gap.py` Taken by hand: claimed 2 planted edits missed of 4, got missed_by_gate=2 count; the perturbation gives 0.0; the null control holds. The vote agrees and sets low.
- **D14-s2-04** verified(low), votes verify/low: 3 classes (perturbed 2); load1 9.1, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ledger_commands.py` 3 of 3 recorded commands give no count. In a checkout with git the arm with the file the lane supplies moves one of them (3 to 2); in a tree without the commit it does not, which is the instrument, not the finding. The gate passes the inputs, so only a hand run meets it.
- **D14-s2-05** verified(low), votes verify/low: planted_accepted=1 of 1; load1 9.71, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/p6_unread_modules.py` Taken by hand: claimed 1 planted reads accepted of 1, got planted_accepted=1 of 1; the perturbation gives 0.0; the null control holds. The vote agrees and sets low.
- **D14-s2-71** weakened(low), votes weaken/low: torn_alive=5 count; load1 9.58, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/registry_leak_solve_gate.py` Vote weighed: The harness calls _solve_tail by hand and shuts down before publish. In the automatic cycle that gap has no suspension point: what follows the write of extras is synchronous up to async_publish_solved, which clears them first.
- **D14-s2-72** weakened(low), votes weaken/low: leaked_attrs=3 count; load1 9.58, thread_factor 0.999. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/order_coupling_co_optimize.py` Vote weighed: The harness replaces _dhw_build, the planner and solve_space with fakes and compares object identity. In real solves the early return does leave a new object (26 calls)
- **D14-s2-73** weakened(low), votes weaken/low: class_count=25 count; load1 9.58, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/livehead_cancel_snapshot.py` Vote weighed: The count holds. Both controls rewrite the field the count reads, so they show the filter works and nothing about cause. One attempt is 78.5 of the 260.3 minutes (181.8 without it)
- **D14-s2-74** weakened(low), votes weaken/low: drift=8 classes; load1 9.58, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/ledger_ratchet_drift.py` Vote weighed: The two open entries are real drift: N-objective-as-money and N-orphan-doc are ratcheted at 0 with their controls on the gate, while the ledger says open with no detector and no barrier.
- **D14-s2-75** weakened(low), votes weaken/low: 3 of 5 stale anchors; --control rc 1; load1 9.58, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/p2_stale_plants.py` The harness the finding names is not in the tree, so I counted the anchors myself: 3 of 5 match nowhere in the file they name, 2 of them nowhere in the package, and --control stops with rc 1. The half about the 900 s limit did not reproduce in the vote. Only a hand run meets it.
- **D14-s1-71** verified(low), votes verify/low: total_outliers=8 count; load1 14.07, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/detect_copy_style.py` Taken by hand: claimed 8 outlier strings, got total_outliers=8 count; the perturbation gives 4; the null control holds. The vote agrees and sets low.
- **D14-s1-74** unreproduced(low), votes weaken/low: not obtained (fixture arm 1); load1 11.16, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/analyze_gh_inputs.py` The input is a listing of refs read from GitHub and is not in the tree; the harness stops without it. Its fixture arms run (1 of 1), the claimed 1 of 49 was not re-taken.
- **D14-s3-01** weakened(low), votes weaken/low: issue_r12_classes=16 classes; load1 17.7, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/ledger_round_gap.py` Vote weighed: Mechanism holds for every round, not only 12. Weakened on two counts. (1) The tree I measure holds no JUDGE.json of ANY round, though the ledger has findings of rounds 1 to 12
- **D14-s3-02** verified(low), votes verify/low: ins_asis_false_stale=170 readings {'dhw_temp_entity': 17, 'heat_pump_supply_temp_entity': ; load1 17.7, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_clock.py` Taken by hand: claimed 170 readings, got ins_asis_false_stale=170 readings {'dhw_temp_entity': 17, 'heat_pump_supply_temp; the perturbation gives 0 (frozen arm); off_clock 342 -> 0. The vote agrees and sets low.
- **D14-s3-03** verified(low), votes verify/low: asis_cost_error=-4.58 %; load1 12.14, thread_factor 1.009. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_events.py` Taken by hand: claimed -4.58 %, got asis_cost_error=-4.58 %; the perturbation gives -0.00 % (delivered arm, 276 calls); the null control holds. The vote agrees and sets low.
- **D14-s3-04** verified(low), votes verify/low: fahrenheit_no_default=6 offenders ['sensor.heat_pump_optimizer_outdoor_temperature_optimiz; load1 12.04, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/no_default_units.py` Taken by hand: claimed 6 offenders, got fahrenheit_no_default=6 offenders ['sensor.heat_pump_optimizer_outdoor_temperatu; the perturbation gives 0 (normalised readings). The vote agrees and sets low.
- **D14-s3-71** weakened(low), votes weaken/low: receipt_ledger_gap_sek=800.0 SEK; load1 11.16, thread_factor 1.002. `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_period_rollover_receipt.py` 800 SEK on the built month end; the vote finds 180 SEK with real phases and 0 at phase 0. Needs a capacity tariff, off by default: low.
- **D14-s3-72** weakened(low), votes weaken/low: outdoor_hours_n1=720.0 h; load1 12.75, thread_factor 1.006. `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_extrapolation.py` Vote weighed: Most of the finder's 15.54x swing is the duty counted twice (D14-s3-75): corrected, the same series moves 4x. The state is rare: the newest 192 samples are stored and restored
- **D14-s3-73** refuted(none), votes refute/low: 30.0 EUR on a direct call; load1 11.13, thread_factor 1.000. `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_peak_defaults.py` 30 EUR on a direct call. In the product the tracker returns before it samples when the tariff is off, so the row stays 0. The `or 45.0` itself is judged in D8-s1-73; repairing that line does not move this harness (30 to 30), so it is no double.
- **D14-s3-74** refuted(none), votes refute/low: 75.0 SEK on a direct call; production row 0.00; load1 11.13, thread_factor 0.999. `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_peak_defaults.py` 75 SEK on a direct call. In the product the row is 0.00 in every state the vote reached, since the tracker returns before sampling without a tariff.
- **D14-s3-75** weakened(low), votes weaken/low: understate_factor_duty25=4.00 ratio; load1 12.18, thread_factor 1.060. `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_probe_double_duty.py` Vote weighed: The arithmetic is wrong, and on real series rather than chosen ones. It vanishes for any pump whose meter never reads exactly 0, because a standby draw makes every interval count as running.
- **D14-s3-76** refuted(none), votes refute/low: 2 (perturbed 0) on hand-made records; load1 11.13, thread_factor 1.001. `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_agreement_gap.py` 2 offenders missed on records the product does not write; the sibling check catches the three mutants (vote).
- **D14-s3-77** verified(low), votes verify/low: missed_monetary_offenders=2 count; load1 12.18, thread_factor 0.992. `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_monetary_unit_gap.py` Taken by hand: claimed 2 count, got missed_monetary_offenders=2 count; the perturbation gives 0; the null control holds. The vote agrees and sets low.
- **D14-s3-78** weakened(low), votes weaken/low: dropped_task_count=20 count; load1 12.08, thread_factor 1.006. `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_dropped_tasks.py` Vote weighed: The 20 of 6 cycles is exact and grows with the window. But 'cannot observe' is too wide: awaited store traffic runs in every cycle, and what is lost is spawned work only. The closing is stated in RestoringHass's docstring

## D7

verified 25, weakened 19, merged 8, refuted 2.

Measured by hand:

- **D7-s1-74** weakened(low), votes weaken/low: baseline_const_modules_over_50=4 count; load1 17.12, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_const_dynamic_reads.py` Vote weighed: ['Perturbation moves as stated: 4 -> 5. As shipped the harness crashes here (exit 1, UnicodeDecodeError) on five macOS sidecar files (._*.py) in the exported tree; re-run unmodified through run_twin.py
- **D7-s2-72** weakened(medium), votes weaken/medium: upper_slab_scalar_vs_batch_diff_floor_rad=26.275325 currency; load1 12.88, thread_factor 1.129. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2-twin/m4_implied_order.py` 26.275325 in the scalar objective against the batch one, 0.0 with the track restored. The figure is no money; 6 of 24 hot-water cells change plan (vote): medium.
- **D7-s2-73** refuted(none), votes refute/low: 9 (perturbed 0); flags that change the sample 0 of 5; load1 12.64, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2-twin/m3_learner_freeze.py` The five flags do not change the sample at all (0.000 K each); refusing it would add 11.4 K of error. Nothing contaminated is learned, so the 9 count identical clean samples.
- **D7-s3-08** verified(low), votes verify/low: parameters_ignored=5 of 5; load1 16.95, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_params.py` Taken by hand: claimed 5 of 5 parameters ignored, got parameters_ignored=5 of 5; the perturbation gives 0. The vote agrees and sets low.
- **D7-s3-10** verified(medium), votes unresolved/medium: 0 reads of slot B (slot A 16); failing checks with B reading A: 0; load1 12.64, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m5_slot_b.py features_inputs` 0 reads of slot B and 0 failing checks when B reads A's sensors; the perturbation gives 1 read. The vote was open. Nothing is wrong in the house today; a swap would pass the gate: medium.
- **D7-s3-72** refuted(none), votes refute/low: 1 (perturbed 0); load1 12.35, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m5_added_modules.py` 1 module without a direct import, 0 perturbed. It is exercised through its importers (3 of 7 fail when it breaks, vote), and no line of it was found that the suite misses.

## D11

verified 24, weakened 14.

Measured by hand:

- **D11-s2-01** weakened(high), votes weaken/high: 15 of 81 ungated merges (17 claimed; null 0), from the verifier's listing; load1 8.36, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s2/receipts.py --prs $HOME/work/prs --suites $HOME/work/suites.json --repo $REPO` Judged from the verifier's own listing (handoff-wip/finder-r13-verify-D11-5), since the input is a GitHub listing this seat does not fetch: 15 merges, not 17, reached main with no green gate and no receipt for the head; 0 when every gate run reads as success. 8 of the finder's 17 came after the ruling that set the condition. Two of them are named as the cause of the reds that #4819 repaired. Nothing on origin checks it after the merge.
- **D11-s2-02** weakened(medium), votes verify/high: 16 by the metric, 4 to 6 with no verdict at all, from the verifier's listing; load1 8.36, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s2/unreviewed.py --prs $HOME/work/prs --repo $REPO` Judged from the verifier's own listing (handoff-wip/finder-r13-verify-D11-5). By the metric 16 merges carry no merge line of a reviewer; once verdicts on rebased heads, members and probe refs are allowed for, 4 to 6 reached main with none, two of them after a blocked one. No broken main is traced to them, so medium.
- **D11-s1-04** weakened(low), votes weaken/low: uncovered_judging=260 count; load1 7.03, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/classify.py` Vote weighed: Development process only: no household meets it. The count holds: 60 of 60 sampled green, 24 of 24 control sites red; 124 of 260 were eligible for the draw. Three attacks land.
- **D11-s2-04** verified(low), votes verify/low: 16 of 18 by my pattern (14 claimed); 0 with the sentence; load1 7.75, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s2/standards.py --api $HOME/work/api --prs $HOME/work/prs` Re-taken without the GitHub inputs: by my own pattern 16 of 18 contracts hold no sentence that text read is data and no instruction (two are retired stubs); the finder counts 14. Nothing mechanical stops a seat from obeying such text, and most seats are sent to the shared terms: low.
- **D11-s2-05** verified(low), votes verify/low: 0, 0 and 0 files; halt-all 1 (grant only); load1 7.75, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s2/standards.py --api $HOME/work/api --prs $HOME/work/prs` Re-taken by search over CLAUDE.md and dev/governance: a seat incident record, a model inventory and a vendor-outage fallback are named in 0 files, a halt-all order in one decision that voids a grant only.
- **D11-s2-07** verified(low), votes verify/low: 32 (perturbed 33); load1 7.75, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s2/retired_path.py` Taken by hand: claimed 32 count, got 32 (perturbed 33); the perturbation gives 33. The vote agrees and sets low.
- **D11-s2-09** weakened(low), votes weaken/low: silent_dead_files=3 count; load1 7.75, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s2/roster_files.py` Vote weighed: Development process only: no household meets it. 3 reproduces, 2 when strings.js is repaired, lost_overlaps 2 -> 0. My list of `files` gives the same three. One is the fault: PLAN.md is the plan group's own output
- **D11-s4-01** weakened(medium), votes weaken/medium: silent_unprotected=2 count; load1 11.16, thread_factor 1.0. `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/ruleset_restore.py` 2 silent exits with the ruleset left disabled, 0 perturbed, 0 null; SIGTERM adds one. Run by hand only, but the branch stays unprotected without a word: medium.
- **D11-s6-01** verified(medium), votes verify/medium: silent_entry_exits=11 count; load1 11.78, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/drive.py` Taken by hand: claimed 11 entry exits silent under the tool's own , got silent_entry_exits=11 count; the perturbation gives 0. The vote agrees and sets medium.
- **D11-s6-02** weakened(low), votes weaken/low: silent_rule_refusals=16 count; load1 11.78, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/drive.py` Vote weighed: The number stands. Wrong control: prepr catches the paths-file line (one FAIL row), as the finding says; entities.py whole over the rules tree prints the null tree's red rows and no other.
- **D11-s6-03** verified(medium), votes verify/medium: unheld_verdicts=4 count; load1 13.27, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/hook_verdicts.py` Taken by hand: claimed 4 unheld verdicts of 5, got unheld_verdicts=4 count; the perturbation gives 0. The vote agrees and sets medium.
- **D11-s6-04** verified(low), votes verify/low: refusal_rows=19 count; load1 14.31, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/rot_absent.py` Taken by hand: claimed 19 vacuous refusal rows, got refusal_rows=19 count; the perturbation gives 0. The vote agrees and sets low.
- **D11-s6-05** verified(low), votes verify/low: dead_rot_lines=1 count; load1 14.31, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/rot_lines.py` Taken by hand: claimed 1 dead defect lines of 5, got dead_rot_lines=1 count; the perturbation gives 0. The vote agrees and sets low.
- **D11-s6-06** verified(low), votes verify/low: vacuous=1 count; load1 12.85, thread_factor 1.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/vacuous_args.py` Taken by hand: claimed 1 vacuous selector rows, got vacuous=1 count; the perturbation gives 0. The vote agrees and sets low.
- **D11-s7-01** weakened(low), votes weaken/low: unproven_lanes=6 lanes; load1 11.84, thread_factor 1.0. `python3 dev/audit/rounds/round13/D11/s7/nightly_fail_open.py` Vote weighed: The mechanism is real: killed by signal 9, decide leaves the job green with 0 lanes run, a record is written, and the next night at the same sha reads UNCHANGED. Three limits lower it.
- **D11-s7-02** weakened(low), votes weaken/low: 19 of 19 sampled sites as the finder's table; 0 to 11 of 11 with the control emptied (237 claimed); load1 11.78, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s7/mutate.py --out R.tsv, and for prepr.sh python3 dev/audit/rounds/round13/D11/s7/prepr_sections.py --out P.tsv` The whole run takes over an hour, so a part was taken: the tool the finding perturbs goes from 0 to 11 of 11 free sites when its control is emptied, and a random sample of 19 of its 470 sites outside prepr.sh agrees with the finder's table. The vote counts 159 free there and 77 of 78 in prepr.sh; as shipped both tools refuse.
- **D11-s7-03** weakened(low), votes weaken/low: 26 of 26 jobs unnoticed by four fast detectors; the pinned job is noticed (16 of 74 claimed against all); load1 n/a, thread_factor n/a. `python3 dev/audit/rounds/round13/D11/s7/jobs_empty.py --uses --out J.tsv --control <each detector named in REPORT.md>` Taken against four fast detectors (the self-tests of gate, prelude, outside and shards): every job of tests.yml and governance.yml can be emptied unnoticed by them. The finder's 16 of 74 stand against all detectors, which were not run in full; the vote finds 5 of 6 required jobs unnoticed, arch-score noticed. Workflows are code-owned, so an emptied job needs the owner's review to land: low.
- **D11-s7-04** verified(low), votes verify/low: false_red_claims=1 count; load1 11.78, thread_factor 1.0. `python3 dev/audit/rounds/round13/D11/s7/record_summary.py` Taken by hand: claimed 1 count, got false_red_claims=1 count; the perturbation gives 0. The vote agrees and sets low.
- **D11-s7-05** weakened(low), votes weaken/low: unnoticed=20 cells; load1 11.78, thread_factor 1.0. `python3 dev/audit/rounds/round13/D11/s7/copy_drift.py` Vote weighed: No check compares the copies: that stands. entities.py whole exits 0 with my four faults in all four copies. But the con

## D13

verified 7, weakened 3.

Measured by hand:

- **D13-s1-01** verified(medium), votes verify/medium: posted_first_yield=138/162=0.852 share; load1 13.77, thread_factor 1.07. `node dev/audit/rounds/round13/D13/s1/measure.mjs` Taken by hand: claimed 0.852 posted, 0.698 with refs; 27 merges flipped; 55 hidden  share; merges; verdicts, got posted_first_yield=138/162=0.852 share; the perturbation gives publish-blocks: hidden_blocks 55->0, flipped 27->0, posted yield 0.685; the null control holds. The vote agrees and sets medium.

## D6

verified 110, weakened 17, refuted 2, merged 2.

Measured by hand:

- **D6-s5-21** verified(low), votes verify/low: false=9 units; load1 16.06, thread_factor 2.59. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/INSTRUMENTS.md` 
- **D6-s5-67** verified(low), votes verify/low: false=2 units; load1 13.77, thread_factor 1.20. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file tools/audit/seat/instruments/scorecard.py.md` 
- **D6-s1-03** weakened(low), votes unresolved/low: 4 of 4 steps with a finite fee (1 unit confirmed of 6); load1 12.88, thread_factor n/a. `REPO=<full clone> python3 dev/audit/rounds/round13/D6/s1/release_prs.py` Line 326 is false: 4 of 4 steps get a finite fee with the entity absent, unavailable or text. The other units of the claimed 6 rest on a clone this box lacks, so the count is not confirmed.
- **D6-s1-05** refuted(none), votes refute/low: 0 false units; load1 12.88, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/doc_probes.py` The sentence holds: with one zone no buffer is carried and the plan does not move.
- **D6-s2-05** verified(low), votes verify/low: 1 message (perturbed 0); load1 14.98, thread_factor n/a. `PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/probes.py notification_texts` 
- **D6-s3-03** refuted(none), votes refute/none: 0 of 1488; load1 11.07, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/ui_claims.py` 0 of 1488 logged calls at or under the cap are misstated; the state above the cap, where the count would be wrong, is not one the solver logs.
- **D6-s4-01** verified(low), votes verify/low: 110 sentences; load1 34.76, thread_factor 1.0. `PYTHONPATH=tests/hastub PY=$HOME/venv-ci/bin/python3 node dev/audit/rounds/round13/D6/s4/refuted_total.mjs` 
- **D6-s10-01** weakened(low), votes verify/low: 4 of 4 facts tried false (25 claimed); load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py fi` findings.py, which the finding cites, is not in the tree. Of its facts I re-took four with the verifier's script, all false; the count of 25 itself is not re-taken, and some facts are one statement twice.
- **D6-s10-02** weakened(low), votes verify/low: 6 of 6 facts tried false (19 claimed); load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py arch` findings.py is not in the tree. Six of its facts re-taken with the verifier's script, all false, among them that Tibber and Open-Meteo are reached through an entity; the count of 19 is not re-taken.
- **D6-s10-03** weakened(low), votes weaken/low: 5 of 6 cells without the credit; load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py wood` Re-taken with the verifier's script, since the cited harness is not in the tree: a combi cell gets no fire credit in 5 of 6 cases, and 0 of 6 with the probe passed as the pump side. Opt-in layout: low.
- **D6-s10-05** weakened(low), votes weaken/low: 2.47 K in the loop at weight 20 (3.42 claimed on one plan); load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s10/findings.py comfort` The cited harness is not in the tree. With the verifier's closed loop, weight 20 dips 2.47 K on the extreme day, 1.38 K on the typical one and 2.45 K on a flat price; a thermostat of the same house dips 2.16 K (vote). The help overstates on single plans, little in the loop.

## D5

verified 392, weakened 50, refuted 7, merged 2.

Measured by hand:

- **D5-s1-01** weakened(low), votes weaken/low: reader_troubles=12 places; vote counts 10 of 12 places hold when each quote is read against its source; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/reader_paths.py` Vote weighed: Two of the 12 rows fail. (a) configuration.md 'when the pre-fill offer is switched on' is true: it describes the page after the optional-sensors screen, and line 30 already says Quick setup offers the pre-fill first
- **D5-s1-02** verified(low), votes verify/low: finding_02=7 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-03** verified(medium), votes verify/medium: finding_03=9 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-04** weakened(low), votes weaken/low: finding_04=5 units; vote counts 5 of 5; executed: a power meter alone gives cop_measured False and not_measurable, a power; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` Vote weighed: The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. The title fits only 2 units (4f325978e8, 401bc82ee0).
- **D5-s1-05** verified(medium), votes verify/medium: finding_05=5 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-06** verified(medium), votes verify/medium: finding_06=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-07** verified(low), votes verify/low: finding_07=5 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-08** verified(low), votes verify/low: finding_08=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-09** verified(low), votes verify/low: finding_09=5 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-10** verified(low), votes verify/low: finding_10=4 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-11** verified(low), votes verify/low: finding_11=22 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-12** verified(low), votes verify/low: finding_12=35 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-13** verified(low), votes verify/low: finding_13=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-14** verified(low), votes verify/low: finding_14=20 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-15** verified(low), votes verify/low: finding_15=3 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-16** verified(low), votes verify/low: finding_16=3 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-17** verified(low), votes verify/low: finding_17=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-18** verified(low), votes verify/low: finding_18=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-19** verified(low), votes verify/low: finding_19=3 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-20** verified(low), votes verify/low: finding_20=4 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-21** verified(low), votes verify/low: finding_21=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-22** verified(low), votes verify/low: finding_22=15 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-23** verified(low), votes verify/low: finding_23=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-24** verified(low), votes verify/low: finding_24=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-25** verified(low), votes verify/low: finding_25=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-26** verified(low), votes verify/low: finding_26=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-27** verified(low), votes verify/low: finding_27=3 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-28** verified(low), votes verify/low: finding_28=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-29** verified(low), votes verify/low: finding_29=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-30** verified(low), votes verify/low: finding_30=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-31** verified(low), votes verify/low: finding_31=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-32** verified(low), votes verify/low: finding_32=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-33** verified(low), votes verify/low: finding_33=3 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-34** verified(low), votes verify/low: finding_34=17 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-35** verified(low), votes verify/low: finding_35=21 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-36** verified(low), votes verify/low: finding_36=22 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-37** verified(low), votes verify/low: finding_37=18 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-38** verified(low), votes verify/low: finding_38=10 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-39** verified(low), votes verify/low: finding_39=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-40** verified(low), votes verify/low: finding_40=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-41** verified(low), votes verify/low: finding_41=4 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-42** verified(low), votes verify/low: finding_42=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-43** verified(low), votes verify/low: finding_43=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-44** verified(low), votes verify/low: finding_44=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-45** verified(low), votes verify/low: finding_45=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-46** verified(low), votes verify/low: finding_46=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-47** verified(low), votes verify/low: finding_47=1 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-48** verified(low), votes verify/low: finding_48=3 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-49** verified(low), votes verify/low: finding_49=15 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-50** verified(low), votes verify/low: finding_50=3 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-51** verified(low), votes verify/low: finding_51=2 units; load1 9.71, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py` 
- **D5-s1-52** verified(low), votes verify/low: long_sentence_units=183 units; load1 11.87, thread_factor 1.000. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py` 
- **D5-s1-53** verified(low), votes verify/low: c3_fail=10 units; load1 12.52, thread_factor n/a. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/concise.py` 
- **D5-s1-54** weakened(low), votes weaken/low: c4_fail=4 units; vote counts 2 of 4 meet C4 when read: features_plan.py#9d8b4eca4a and replan.py#791d0ace8d; load1 12.52, thread_factor n/a. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/concise.py` Vote weighed: The other two state a reason that deletion loses, which C4 excludes: arch_score_head.py#fd246efbc5 says why the table is empty (the write goes to a new context, which is no site)
- **D5-s10-18** verified(low), votes verify/low: 6 units, 4 of them the finding's (perturbed 0); load1 40.22, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file .claude/workflows/web-fix-wave.js` 
- **D5-s10-33** verified(low), votes verify/low: 3 units, 1 of them the finding's (perturbed 0); load1 38.74, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file .claude/workflows/web-stamp.js` 
- **D5-s10-44** refuted(none), votes refute/low: 0 of 1; load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/claims.py --file tools/audit/archscore/planted/redteam/05_coord_mixin_relocation.py` The name resolves: coord_footprint_v1 stands in dev/programme/rosters/wave-r9-groups.json.
- **D5-s2-17** verified(low), votes verify/low: rows=1 claims; load1 13.77, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/hotfile_conflicts.py` 
- **D5-s2-28** verified(low), votes verify/low: rows=1 claims; load1 12.63, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_cop_partload.py` 
- **D5-s2-34** verified(low), votes verify/low: rows=1 claims; load1 12.63, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_i1_sweep_guards.py` 
- **D5-s2-36** refuted(none), votes refute/low: 0 of 1; load1 9.75, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_plan_page_mutants.py` Re-checked against the driver: the sentence holds, 0 of 1.
- **D5-s2-38** verified(low), votes verify/low: rows=1 claims; load1 16.06, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_roster_sync_base.py` 
- **D5-s2-61** verified(low), votes verify/low: rows=1 claims; load1 15.98, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/room_lift_solve.py` 
- **D5-s2-64** verified(low), votes verify/low: rows=1 claims; load1 12.43, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/vendor_text_census.py` 
- **D5-s2-67** refuted(none), votes refute/low: 16 raw, 1 of 476 stripped; load1 3.85, thread_factor n/a. `REPO=<git repo> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/comment_check.py --out F; awk -F'\t' '$6!="-"' F | grep -c ^tests/features_actuation.py` The 16 come from counting comment markers as words; stripped, 1 of 476 is left and that one is a table.
- **D5-s3-11** weakened(low), votes weaken/low: c1_false[M3:heat_curve.py]=2 units; vote counts 1 of 2 units; load1 13.81, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /heat_curve.py` Vote weighed: Re-run as the header says: 2, equal to the claim. Perturbation --fix heat_curve.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 21 rows for the file, the title says 21.
- **D5-s3-26** weakened(low), votes refute/low: 1 clause, ambiguous tense; load1 3.85, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /comfort_band.py` Read beside the code: the paragraph tells how things were, but this clause stands in the present and climate.py:139 now sets the slider maximum to the configured ceiling. A reader of today is misled by one clause, so it is kept at low instead of ruled out.
- **D5-s3-27** verified(low), votes verify/low: c1_false[M4:comfort_floor.py]=1 units; load1 12.63, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /comfort_floor.py` 
- **D5-s3-31** weakened(low), votes weaken/low: c1_false[M4:coordinator.py]=52 units; vote counts 44 of 52 units; load1 13.77, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /coordinator.py` Vote weighed: Re-run as the header says: 52, equal to the claim. Perturbation --fix coordinator.py: to 0, and no other file's count moved (56 of 56 files isolated). Denominator: the ledger holds 742 rows for the file, the title says 742.
- **D5-s3-62** refuted(none), votes refute/low: 0 of 1; load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py --file /freq_control.py` A bucket over the bound reaches every target first, so the answer is the middle of the lowest evidenced bucket: what the comment calls the floor. Loose, not false.
- **D5-s4-02** weakened(low), votes weaken/low: combi_written_c=55.00 degC; vote counts 334 of 534 cells under the need at step 5, 287 at step 1, 260 at step 0.5; lowest tap marg; load1 38.86, thread_factor 1.00. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s4/probes.py` Vote weighed: What goes wrong in the house: the store is asked for less than the need by up to 4.44 K (0.89 K on a 1 C step), but the
- **D5-s4-26** verified(low), votes verify/low: c1_false_comments[custom_components/heatpump_optimizer/setpoint_check.py]=3 units; load1 16.06, thread_factor 1.02. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s4/c1.py --file setpoint_check.py --list` 
- **D5-s5-21** refuted(none), votes refute/low: 0 of 1; load1 3.85, thread_factor 1.00. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D5/s5/claims.py --only dev/audit/harnesses/ci3885_queue.py` A planted job after a newer head has its minutes counted, as the sentence says: 0 of 1.
- **D5-s6-02** verified(low), votes verify/low: false_units[tools/audit/enumerate.py]=1 units; load1 17.27, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py` 
- **D5-s6-04** verified(low), votes verify/low: false_units[tools/audit/enumerate.py]=1 units; load1 13.47, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py` 
- **D5-s6-10** verified(low), votes verify/low: false_units[tools/audit/enumerate.py]=1 units; load1 14.13, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py` 
- **D5-s6-15** refuted(none), votes refute/none: 0 of 1; load1 n/a, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py` review_packet.py:443 returns an empty text when no branch is read: no branch, no command, as the sentence says.
- **D5-s6-25** verified(low), votes verify/low: false_units[tools/audit/enumerate.py]=1 units; load1 14.07, thread_factor 1.000. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py` 
- **D5-s6-36** refuted(none), votes refute/none: 0 of 1; load1 0.0, thread_factor n/a. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py` The register arm runs: the self-test prints its cases and ends 0. The sentence holds.

## The 30 clean rows drawn at random (seed 13)

Same as the row 29, different 0, not taken 1. The draw was made when 707 of the 1012 rows were in, so the later groups could not be drawn; those (D5-s1, D0-s1, D0-s2, D14-s2, D14-s3, D11-s1, D9-s3) were taken by hand before their rows came.

| id | row | mine | |
|---|---|---|---|
| D5-s2-64 | 1 | rows=1 claims | load1 12.43, tf 1.00 |
| D5-s3-27 | 1 | c1_false[M4:comfort_floor.py]=1 units | load1 12.63, tf 1.00 |
| D4-s3-03 | 96.1 | legend_gap_max=96.1 px | load1 11.86, tf 1 |
| D5-s2-34 | 1 | rows=1 claims | load1 12.63, tf 1.00 |
| D2-s2-74 | 1.6098 | dhw_55_ratio=1.6098 ratio | load1 12.63, tf 1.0 |
| D5-s2-28 | 1 | rows=1 claims | load1 12.63, tf 1.00 |
| D4-s3-04 | 7.2 | bar_start_spread_max=7.2 px | load1 11.13, tf 1 |
| D17-s3-05 | 3 | f5_receipts_fired_not_delivered=3 count | load1 12.63, tf 1.000 |
| D13-s1-01 | 138/162=0.852, 113/162=0.698; flipped 27 | posted_first_yield=138/162=0.852 share | load1 13.77, tf 1.07 |
| D6-s5-67 | 2 | false=2 units | load1 13.77, tf 1.20 |
| D5-s2-17 | 1 | rows=1 claims | load1 13.77, tf 1.00 |
| D5-s3-31 | 52 | c1_false[M4:coordinator.py]=52 units | load1 13.77, tf 1.00 |
| D1-s3-86 | 7 | overflow_crashes=7 count | load1 13.47, tf 0.998 |
| D5-s6-04 | 1 | false_units[tools/audit/enumerate.py]=1 units | load1 13.47, tf 1.000 |
| D17-s2-73 | 2 count | disabled_dhw_refusals=2 count | load1 13.27, tf 1.000 |
| D9-s1-04 | 189.36 Pi s; optimize_per_cycle_max 2; 13 of 17 cycles over B1 | not taken (rc None) | |
| D1-s2-73 | 22.5 | valve_target_after_loss=22.5 degC | load1 12.93, tf 1.000 |
| D5-s3-11 | 2 | c1_false[M3:heat_curve.py]=2 units | load1 13.81, tf 1.00 |
| D14-s1-71 | 8 | total_outliers=8 count | load1 14.07, tf 1.000 |
| D5-s2-68 | 1 | rows=1 claims | load1 14.07, tf 1.00 |
| D5-s6-25 | 1 | false_units[tools/audit/enumerate.py]=1 units | load1 14.07, tf 1.000 |
| D5-s6-10 | 1 | false_units[tools/audit/enumerate.py]=1 units | load1 14.13, tf 1.000 |
| D2-s1-72 | 2.7951 | max_buffer_gap_k=2.7951 K | load1 15.98, tf 1.0000 |
| D5-s2-61 | 1 | rows=1 claims | load1 15.98, tf 1.00 |
| D5-s4-26 | 3 | c1_false_comments[custom_components/heatpump_optimizer/setpoint_check. | load1 16.06, tf 1.02 |
| D5-s2-38 | 1 | rows=1 claims | load1 16.06, tf 1.00 |
| D6-s5-21 | 9 | false=9 units | load1 16.06, tf 2.59 |
| D7-s1-74 | 4 | baseline_const_modules_over_50=4 count | load1 17.12, tf 1.000 |
| D7-s3-08 | 5 | parameters_ignored=5 of 5 | load1 16.95, tf 1.000 |
| D5-s6-02 | 1 | false_units[tools/audit/enumerate.py]=1 units | load1 17.27, tf 1.000 |


## Leads

- `docs/configuration.md:695-697` and `:712` name `tuya_heat_pump` five times and point at a Modbus package file in it (`docs/modbus/rotenso_windmi_gchv.yaml`) that the notes say was removed on 2026-12-04. The mentions are counted here; the other repository was not read. A text fault of class I5 without a finding of its own.
- `dev/audit/harnesses/k1725_blas_kernel_gap.py` ends with rc 1, `ValueError: too many values to unpack (expected 8)`, and `.github/workflows/kernel-points.yml:106` runs it. Measured here; class N-move-stale-path, beside D9-s3-75 (h8 and h9 stop in the same way).
- The advisor's house-meter row: 26.25 and 30 EUR come only from payloads the harnesses write; the verifier counted 0 above zero in 12 production cells. Repairing `or 45.0` (D8-s1-73) is a clean-up, the row that can never exceed zero is the larger fault and has no finding.
- `tools/audit/regret_oracle.py` holds each channel under the pump limit, not their sum: 4 of 4 winning schedules of D0-s3-73 exceed the pump. An instrument fault, class P3, without a finding.
- D2-s2-76: the verifier reached a cap 1.4820 kW too low by another route. The filed harness is void; a new one would decide it.
- The mutant that puts the heating text on the hot-water add button survives: `tests/card.mjs` ends with rc 0 on the clean card and rc 0 on the mutant (own run). It belongs to D4-s3-10, whose gate states open no slot menu.
- The baseline archive carries macOS `._*.py` files. Every harness that globs `*.py` stops on them; whoever re-runs one needs a copy without them.
- Repaired after the baseline (#5064, #5065, #5066, #5067, #5070, #5079): only their numbers and short names were given to this seat. No finding here is named the same fault, since GitHub was not read.

## Coverage nobody reached

- D10-s1 and D10-s3, step M1, cell C1 (from the notes).
- D16: the test house sets the shortest runs to 0, so the late-quarter fault of #5079 cannot show in any D16 number.
- D4-s3-72: the chart marks set their colours as SVG attributes at draw time. They were taken with the DOM rig (11 failing, least 1.06:1), not in the browser; D4-s3-71 and D4-s3-03 were taken in Chromium.
- D10-s2-76, D11-s2-01, D11-s2-02 and D14-s1-74 rest on pages or listings outside this box. They stay `unreproduced`: no kill, no pass.
- D6: for the scopes s3, s4, s6, s9 and s11 a reproduced row shows that the code was found, not that the sentence was tested. Their verdicts lean on the vote.
- D9: host times are provisional; no Raspberry Pi was measured.
- D11-s3 is no part of this pass.

## What was not measured by hand though the rule asks for it

- D6-s3-05: the row's 5 against the claimed 4 is explained by one sentence more; my own run was stopped after 14 minutes on a loaded machine.
- D11-s7-02 and D11-s7-03: a part of each, named in the verdict, since the whole takes over an hour.
- D11-s2-01 and D11-s2-02: judged from the verifier's own listing, as the orchestrator's note asks.
- D12-s2-75 and D12-s1-74: the half that needs a real Home Assistant package rests on the vote.

