Fix review: blocked ad1ea5dc9aa9ef8a6fb6d5d612b25447dd576d97 mutation-vacuous: dhw_learning.py:124, dhw_learning.py:125, dhw_learning.py:168, draw_range.py:979, pump_signals.py:644, pump_signals.py:688, pump_signals.py:690 survive with no ledger row

pending-ci: gate

Round 1, full scope. PR #4845, merge base 3938f8d7d1. The production fix moves every finder harness as the body says; two items block.

## Blocking findings

1. mutation-vacuous. Ten mutants on seven added sites survive at this head. `ev/mutants-fast.txt` holds the drive over features_dhw, features_model, features_inputs, features_actuation and guard_pins; `ev/mutants-features.txt` holds tests/features.py on the sites that left open, with a green null arm. None has a ledger row, so `tests / mutation` stays red. The body lists them under "Unpinned sites" as mutation-autofix's to pin; that job pins kills only.
   CI's pin lanes, which drive the whole suite, already named the first four sites at 9a8f81897d (job 158495376229: "4 added site(s) left alive"):
   - custom_components/heatpump_optimizer/dhw_learning.py:124 CMP_BOUND (`<=` to `<`): behaviour differs. An unheated sample exactly 15 min after the charge end stops settling, which a 5 or 15 min cadence reaches.
   - custom_components/heatpump_optimizer/dhw_learning.py:125 CMP_BOUND (`<=` to `<`): differs at exactly 30 min with the tank still falling.
   - custom_components/heatpump_optimizer/dhw_learning.py:168 CMP_BOUND, four mutants (`0.02 <=`, `< DHW_COOLING_MAX_SAMPLE_HOURS`, `drop > 0.15`, `>= 0.05`): each differs on its own edge.
   - custom_components/heatpump_optimizer/pump_signals.py:644 GUARD_OFF: no difference on 18 raw values, so it reads as equivalent.
   Three more survive the five fast drivers and tests/features.py; I did not run the remaining drivers on them, and two of CI's four pin shards at this head were still running when this was written:
   - custom_components/heatpump_optimizer/draw_range.py:979 CMP_BOUND (`>= CEILING_OVERDRAWS` to `>`): differs. This is #4670's own threshold; no check holds a store with exactly two samples over the bound.
   - custom_components/heatpump_optimizer/pump_signals.py:688 GUARD_OFF: differs. After a missed off event the latch stays set, and the next run the cycle sees books no rescue (#4434). The in-tree fallback check fires the off event, so it never reaches this arm.
   - custom_components/heatpump_optimizer/pump_signals.py:690 RETURN_DEL: equivalent, since a started edge implies the booster reads on.
   Killed by tests/features.py after surviving the fast drive, so not owed a check, only a pin: custom_components/heatpump_optimizer/heat_energy.py:381 and custom_components/heatpump_optimizer/heat_energy.py:629.
   Repair: a check for each of the eight that differ (`ev/probe_survivors.py` and `ev/probe_survivors2.py` hold a distinguishing input for each) and a `survivor_triage` row, verdict `equivalent`, for the two that do not. Carry: dismissed: this pull request's own fixer repairs it before merge
2. class-open, #4670: a floor-censored store with fewer than two high samples still becomes the learned top. The new check's title says "a floor-censored ceiling draw never becomes the learned top", and the issue's property is the same. `ceiling_contradicted` needs `CEILING_OVERDRAWS` = 2 samples above the median. With the configured minimum below the real floor (the issue's seam b) or a load-limited draw at 1.2 x floor (seam c), `ev/probe_ceiling.txt` reads the same at base and head:
   - cfg_low, 12 of 12 at 1.5 kW: solve max 1.50 kW, `measured_below_configured`, both ends.
   - cfg_low, 11 of 12 at 1.5 kW and one at 5.0 kW: 1.50 kW, both ends.
   - partial, 12 of 12 at 1.8 kW: 1.80 kW, both ends.
   The issue's own 8 + 4 mix is fixed (1.50 to 6.00 kW), and so is the store-only seam (a) even when all 12 are censored. The finder's harness always supplies four samples at the top, so it cannot show this. An existing release limits it: two ordinary intervals drawing over the learned top drop the store. The body states no residue. Repair: refuse these stores, or state the residue in the body and narrow the check's title and the `ceiling_contradicted` docstring to what they hold. Carry: dismissed: this pull request's own fixer repairs it before merge

## Evidence

RESULT suites at head: features_dhw 32/32, features_model 336/336, features_inputs 181/181, structure rc=0. The union in the two test files keeps both blocks and both run.
RESULT #4669 tank_fall.py: cells over 5% 8 to 0 of 30 per combi type, worst share 0.873 to 0.005.
RESULT #4587 k3_C_unseen_charge.py: 4.000 to 0.000 kW, COP refusal None to blended_duty; the three null arms unchanged.
RESULT #4670 draw_censored.py: three censored arms 1.50/1.50/1.80 to 6.00 kW, uncensored 5.00 at both ends. The harness calls `at_running_floor` with two arguments and stops at head; I added the third argument (reviewer's port).
RESULT #4647 pc_switch_back.py, valve_upper_direct_slab: external_station 0.0566 to 0.0000 K, internal_coil 0.0363 to 0.0190 K, tank_in_tank 0.0314 to 0.0105 K. Leak arms A, B, C and null are 0 at both ends. The residue is stated in the body.
RESULT #4434 b3_booster_runs.py: rescues_booked 0 at both ends, flat by design as the body says (its fake emits no state events). The companion check in features_inputs.py passes at head, and pump_signals.py:651 RETURN_DEL turns it red.
RESULT #4726 probe.py dhwl510, line moved to 527 (reviewer's port): differs=1 at head.
RESULT claims: env_drift --all reports no unclaimed drift and no stale fixture; claims-only ok. VERSION, manifest version and notes heading untouched.
RESULT merge-tree against origin/main e24da1b7f0: clean.
RESULT booster listener lifecycle, by reading: it runs through the `@callback` tracker, is dropped by the entry's unload callback (failed first refresh included), and is registered again on reload.
RESULT pins: this PR adds or changes 42 `killed_by` rows. Each was re-driven at this head against the driver it names, and all 42 hold (`ev/pins-recheck.txt`).

## Notes

- Note: root-cause-unanswered: `tests / fast (3.14, 4/4)` is red on `tests/class_ratchet.py`, N-swallowed-failure 56 above its recorded 54. It is inherited: head, merge base and origin/main e24da1b7f0 give the same count and the same seams, and this diff adds no `except`. Main needs the repair. Carry: #3784
- Note: the ported harnesses and the probes in ev/ are the reviewer's, not the finder's. Carry: dismissed: disclosure only, nothing owed
