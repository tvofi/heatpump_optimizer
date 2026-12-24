fix: fit heat loss and gains per hour of day, run experiments at 30 minutes, and size every sample limit by the interval (R12-SEAM-learners-sysid-F)

stacked on 324ee832aae81a54ce0133ea46cbb16ec9301b94 (`handoff/r12-batch-a`, which holds 184f5c2283d17344659b54954fbc5a0c40ae9d8a of `handoff/r12-fix-learners-admission-f`). The design is c057a1ae2dd065ecfae8c311ef8b10149866ffa2, with the four rulings that dispatched it. Every finding was measured again at 184f5c2283 first; "base" below means that commit.

| finding | reading at the base | at this head | null control |
|---|---|---|---|
| D2-s3-81, learned / true hourly shape of the gains | 0.2279 (judge); the in-tree check fails | 1.0000 | flat gains move nothing |
| D2-s3-82, heat-loss error at 0.1 degC room noise, five weathers | +0.2005 (judge) | +0.0062 (-0.0369 to +0.0871) | no noise: 0 |
| D2-s3-05, the same at 1 and 2 K outdoor noise | -0.1797, -0.4707 (design) | +0.0085, +0.0263 | no noise: 0; a dT that moves only with the hour of day is no evidence |
| D2-s3-83, charging samples to within 1 K after a sensor change | 2.5: already cured by the base for the supply, buffer and hot-water sensors; the coupling share survived a changed buffer or wood tank sensor | 2.5; the coupling share is voided too | an unchanged install keeps all sixteen states |
| D5-s3-09, bad windows that leave samples behind | reproduces at 184f5c2283; the batch this now stacks on cured it on its own, and its helper is the one kept | 0 | a longer clean list loads its last window |
| D14-s2-07, samples a restart keeps of 21 with one over 75 K | 0 | 20 held, 20 kept | leads of 0 and 75 K themselves are kept |
| D6-s1-88, no-sample intervals; sweeps not of 5 half hours; probe cells unlike their size | 1; 3; 5 | 0; 0; 0 at the interval in force (see Null control) | 30 min equal at both ends |
| D6-s11-10, false texts of five | 5 | 1, a harness residue: it expects 60-minute commands, which no longer exist | |
| D7-s2-01, weight of a night without measured heat | up to 1.0 | at most 0.5; of 78 stress nights 10 fits over 10 % wrong are still adopted, as ruled, but after the blend no scale moves over 10 % (worst 0.107 before, by the design, and 0.085 now) | a metered night keeps 1.0 |
| D3-s1-03, the prior pins | a halved prior passed every check; the doubled case no longer reproduces, one check already catches it | halved and doubled both fail | the metered night does not move with the COP prior |

Leads: sweep levels skipped at 60 and 120 min (7) reproduces and is D6-s1-88's defect. The probe past its window reproduces and is fixed. The heat-loss scale kept after an outdoor sensor change does not reproduce: at 184f5c2283 the scale 1.3 with 60 samples reads 1.0 with 0 after the change, because its `SENSOR_LEARNERS` table voids it. The check here pins ruling 3's nulls: a restart, an unavailable sensor and the same entity saved again empty nothing. The two mutation survivors of `_slab_drift_bias_halfwidth`: 2035e51b has its test. ad24faa5's comparison is deleted, because at cost3 <= cost4 the F value is at most 0, the later test returns 0.0, and nothing separates the two.

What changed, and what each choice replaced:

- **The joint fit** centres each hour of day and takes the dT one interval earlier as its instrument, so the noise in it is not in the residual.
- **Its variance gate** is 2 K^2 within the hours, not 4 K^2 in all. This departs from the design's "the gates stay", under ruling 4's "if you find a cheap way". A 2 K daily swing used to fill half of the 4 and is now centred out, so calm months fell back to the older fold. Calm weather, three seeds each: 0.1 degC readings +0.0025, +0.0314, -0.0019 (gate 4: -0.1074, +0.0314, -0.1589; base: +0.0235, +0.0258, +0.0213); 0.1 degC white noise +0.0363, -0.0331, -0.0089 (gate 4, the judged seed: -0.0786; base: +0.5797, +0.3469, +0.5231). At a 1 K spread the gate stays shut and 0.1 degC readings read -0.142 on two seeds. A test holds six cells under 0.05, inside the ruled 0.15. A longer lag (2, 4, 8 intervals) was tried and does not help.
- **The flow bias's sensors** extend the base's `fabric_learning.SENSOR_LEARNERS`. The design's second table and its own stored stamp were drawn before that table existed, and two would be a parallel mechanism.
- **An experiment** updates every 10, 15 or 30 minutes, never slower than configured. The phase decides; nothing is stored.
- **One function**, `longest_sample_hours`, gives the longest gap that is still one cycle: the floor each site had, or 1.25 intervals. `pairs_interval` is handed the limit instead of importing it.
- **A probe** waits, or is cut, so that it ends in the cheap night. The pinned check "a probe starts at 03:00 on a night too short for a sweep" is reversed, with its reason beside it (ruling 1).
- **An unmetered night** moves the scale at most half way (ruling 2). One estimated heating sample makes a night unmetered.

Two accepted costs, from the design: at 120 min a real power cut that leaves the last save 90 to 150 min old no longer reads as one; and lowering the interval from 120 to 30 can open the recovery window once, as today.

Merge with the batch, by union: the early cut-off takes the interval in force and the hand-back its own step; the next-room gate reads `SOLVING_MODES` and the interval in force; `flow_lift.py` keeps the batch's `_stored_window` and drops this branch's second one; the sensor paragraph keeps the batch's room heat source exception; both check blocks of `tests/features_actuation.py` stay.

Combination matrix (D12): the design's section "Siblings and D12 matrix" is it. Each row's behaviour is driven in `tests/features_model.py`, `tests/features_actuation.py` or `tests/features_inputs.py`; intervals 10, 15 and 30, no wood tank, recovery off and gains learning off are the nulls. `tests/golden.py` in drift mode reports no drift, so nothing is claimed. The design's three searches were run again on the merged tree and return no further limit on one cycle's length.

Texts written to the new behaviour: `docs/how-it-works.md` (sensor changes, the outage gap, unmetered nights, the interval during experiments, the probe's window, the sweep's reason, the internal-gains row) and `docs/configuration.md` (*Recalculate every*). The README's "half an hour each" is now true and stays.

The design's three carries stand as its section "Decisions, carries, limits" routes them, and nothing is added: the joint moments are not stored, so a restart returns to the per-hour fold until 192 samples (issue 4750); the upper end of `pairs_interval` is now the longer of 2 h and 1.25 intervals (the card's visual group); the class id N-fixed-cycle-length is not in `dev/audit/config/bugclasses.json` (the product class-close group). They are stated here and not under Forward-carry because the offline carry check reads the round-11 roster, which knows none of the three; all three are in `handoff/audit-r12-roster`.

Release notes line: another outdoor, supply, buffer, hot-water or wood tank sensor empties what was learned from the old one; a restart or an unavailable sensor empties nothing. Measurement experiments now recalculate at least every 30 minutes, whatever *Recalculate every* says.

## Head

`40dc2bb2a75bdb5d64b96624dd92ce49a436ee55`

## Mutation proof

`PYTHONPATH=tests:tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 324ee832aae81a54ce0133ea46cbb16ec9301b94...HEAD --mutant '<below>' --cmd '<the script it names>'`, taken at ec7ac46fbf12786b1a9959b9e4ec3e6d44fb7fea; the head differs from it by one deleted ledger pin, two shorter test docstrings, two rows of the learner register in `tests/entities.py`, and two typing repairs (`_schedule_next_cycle`, and the probe's text without a start time):

- `PROOF custom_components/heatpump_optimizer/early_cutoff.py:180 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:10612 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/external_heat.py:473 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8776 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/fabric_learning.py:448 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sysid.py:1350 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

Every other mutant the runner draws from this diff was run too, with this branch's own check blocks as the command. What survives: a docstring; the two texts now read from one constant; the deleted `cost3 <= cost4`, equivalent as shown above; and three lines that `tests/features.py` or the rest of `tests/features_model.py` pins (the drift reason, a zero-length wood interval, a profile of 25 hours).

## Null control

The base 184f5c2283 with this branch's check blocks run on it statement by statement: of the 33 in this branch's own section of `tests/features_model.py`, 12 fail and 11 meet a name or an argument the base lacks. The 10 that pass there are nulls and pins of behaviour that must not move. In `tests/features_actuation.py` 8 fail before the script stops at a missing argument, and in `tests/features_inputs.py` its new check fails (0.0 kWh credited at 60, 90 and 120 min).

Finder harnesses, base 184f5c2283 against this branch before the merge:

- `m5_joint_gains.py` (sha1 1759a2097c4a2c8c837083ec6005668b5b7e3c40): shape ratio 1.0000 at the head; `--seeds --only w0.1` +0.0062; `--noise --only syn2` the calm rows above. The base column of the first two is the judge's.
- `m5_cells.py` (sha1 f1652885dcc6df6650863c777486ecbee88cee9f): 2.5 at both ends.
- `findings2.py` (sha1 82d20d0594e9d7f81c23039a47a5bf1cf74c10be): 1, 3, 5 at the base. It reads the interval once at setup, so unaided it reads 0, 2, 5 at the head; given the interval in force by the design's `cadence_arm.py` it reads 0, 0, 0.
- `f_false_rows.py sysid` (sha1 f84c2e732d854abb171990ceefa8cff56600db84): 5 and 1.
- The harnesses of D2-s3-05, D3-s1-03 and D7-s2-01 are on no ref; the design's rebuilt probes at c057a1ae2d stand in.

## Figures

none

## Architecture score

- `coord_footprint`: 2513 -> 2514 against 324ee832aa (dS -0.0006): the one statement hands Home Assistant's scheduler the interval in force, which only the coordinator can do. Parsing the stored gains profile moved to `fabric_learning.py`, its owner, and paid for the rest.

## Red checks

- `mutation` (`tests / mutation`): predicted red until `mutation-autofix` pins the sites under `## Unpinned sites`. The cheaper detector exists and named them before the handoff: `tools/pr/ci_predict.py`, about two minutes.
- `arch-score` (`arch-score / arch-score`): red on a commit this branch stacks on, not on this branch, which has had no run. This head reads dS +0.0790 IMPROVES against main b3809bfe1a, and the batch alone +0.0796. The cheaper detector exists and was run before the handoff: `tools/audit/archscore/score.py --diff`, about half a minute.

No pull request run has graded this branch. What the scoped gate names against 324ee832aa was run here. Three scripts were red and are repaired: `tests/doc_claims.py` (two docstring sentences over 40 words), `tests/entities.py` (two rows of the learner register named guards that had moved) and `tests/typing_ruler.py` (two errors). After the repairs, which touch four production lines, these were run again and are green: `tests/features.py`, `tests/typing_ruler.py`, `tests/structure.py`, `tests/class_ratchet.py`, `tests/guard_pins.py`, `tests/finite_boundary.py`, `tests/config_flow_steps.py` and the `features_*` scripts of the model, actuation, surface and cycle seams. `tests/entities.py` was run again too: the register rows are green, and 1 of 3312 checks fails, "a stand-in on PATH wins in a bash -c under a BASH_ENV that re-prepends a toolchain (#2835)". It passed in the run before, its control arm is what failed, and this diff touches nothing it reads; the cause was not established, and this box's shell profile is the likely one. `tests/doc_claims.py` was run again before the two typing repairs. The other scripts were green before the repairs and were not run again. `tests/stress.py` and `tests/harness_headers.py`, which measure the machine, are left to CI.

## Forward-carry

none

## Friction

none

## Approval

Pending: `@tvofi`'s approving review before the merge; `dev/governance/dimensions/D15.md` is policy, and its change comes from the batch this stacks on, not from this group. No budget cap is raised.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

## Unpinned sites

The sites of this diff were each applied and killed by this branch's checks; those in files it does not touch come from the batch this stacks on and were disposed there. The 32 pins whose lines are gone are deleted.

- `custom_components/heatpump_optimizer/accuracy.py:801 CONST`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/accuracy.py:807 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/accuracy.py:807 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/boost.py:132 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/boost.py:132 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:536 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:916 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:916 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:996 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:996 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1001 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1121 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1121 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1205 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1243 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2843 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2848 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5119 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5119 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5134 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5134 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5134 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5137 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5714 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5714 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6721 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8781 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8943 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8949 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8949 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9056 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9186 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9301 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9303 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9645 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9645 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9718 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9919 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9929 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:10477 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/external_heat.py:294 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/external_heat.py:294 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:285 CONST`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:291 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:291 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:307 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:307 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:311 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:321 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:321 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:323 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:325 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:325 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:328 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:373 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:379 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:381 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:381 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:382 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:383 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:388 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:391 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:458 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:467 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:467 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:472 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:487 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:489 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:489 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:494 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:193 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:269 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:269 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:139 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:216 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:222 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:231 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:962 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:964 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:967 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:970 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1242 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1314 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1317 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1368 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:137 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:139 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:139 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1191 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1300 CONST`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1350 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1641 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1642 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1664 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1686 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1686 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1691 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1730 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1732 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1746 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2712 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2777 RETURN_DEL`: pinned by mutation-autofix
