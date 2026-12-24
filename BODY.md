fix: fit heat loss and gains per hour of day, run experiments at 30 minutes, and size every sample limit by the interval (R12-SEAM-learners-sysid-F)

stacked on 4623d0edbece451292d3d31bd79af3880a78a15b (`handoff/r12-batch-b`, which holds 184f5c2283d17344659b54954fbc5a0c40ae9d8a of `handoff/r12-fix-learners-admission-f`). The design is c057a1ae2dd065ecfae8c311ef8b10149866ffa2, with the four rulings that dispatched it. Every finding was measured again at 184f5c2283 first; "base" below means that commit.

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
- **The last command** of an experiment stands one interval like the others. The review of 40dc2bb2a7 blocked on this: `step` ends an experiment in the call that returns its last command, so the scheduler read an ended phase and let that command stand for the whole configured interval, and a probe sized for 2.0 h ran 3.5 h at 120 minutes. `SystemIdentification` now keeps when it last returned a command, and the experiment's interval stays in force while that command stands. A flag cleared in the next cycle was refused: a mode change in between would leave it set.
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

`4549481ee7ca2b6246b268823419e60d350aef53`

## Mutation proof

`PYTHONPATH=tests:tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 324ee832aae81a54ce0133ea46cbb16ec9301b94...HEAD --mutant '<below>' --cmd '<the script it names>'`, taken at ec7ac46fbf12786b1a9959b9e4ec3e6d44fb7fea; the head differs from it by one deleted ledger pin, two shorter test docstrings, two rows of the learner register in `tests/entities.py`, and two typing repairs (`_schedule_next_cycle`, and the probe's text without a start time):

- `PROOF custom_components/heatpump_optimizer/early_cutoff.py:180 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:10612 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/external_heat.py:473 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:8776 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/fabric_learning.py:448 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sysid.py:1350 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

The repair after the review adds lines, so it was mutated by hand on this head, `python3 tests/features_actuation.py` as the command: returning the phase's interval alone, each of the rule's three bounds moved or dropped, and either of the two stamps deleted were six edits, six kills. Before the repair 4 of its 291 checks were red, among them the driven one: the last command stood 60, 90 and 120 minutes for a fit, a probe and a sweep, and 30 at a 30 minute interval, the null control.

Every other mutant the runner draws from the first diff was run too, with this branch's own check blocks as the command. What survives: a docstring; the two texts now read from one constant; the deleted `cost3 <= cost4`, equivalent as shown above; and three lines that `tests/features.py` or the rest of `tests/features_model.py` pins (the drift reason, a zero-length wood interval, a profile of 25 hours).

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

- `coord_footprint`: 2499 -> 2500 against 4623d0edbe (dS -0.0006): the one statement hands Home Assistant's scheduler the interval in force, which only the coordinator can do. Parsing the stored gains profile moved to `fabric_learning.py`, its owner, and paid for the rest.

## Red checks

- `mutation` (`tests / mutation`): predicted red until `mutation-autofix` pins the sites under `## Unpinned sites`. The cheaper detector exists and named them before the handoff: `tools/pr/ci_predict.py`, about two minutes.
- `arch-score` (`arch-score / arch-score`): red on a commit this branch stacks on, not on this branch, which has had no run. This head reads dS +3.4876 IMPROVES against main 4230235afb. The cheaper detector exists and was run before the handoff: `tools/audit/archscore/score.py --diff`, about half a minute.

No pull request run has graded this branch. At this head the group's own tests and the short checks were run and are green: `tests/features_model.py`, `tests/features_actuation.py`, `tests/features_inputs.py`, `tests/features_surface.py`, `tests/guard_pins.py`, `tests/finite_boundary.py`, `tests/typing_ruler.py`, `tests/structure.py`, `tests/comment_ratchet.py` and `tests/closure.py no-copies`. The long suites are left to the cloud test, as ordered.

The whole scope was run at 40dc2bb2a75bdb5d64b96624dd92ce49a436ee55, before the batch-b merge and the repair. Three scripts were red there and were repaired: `tests/doc_claims.py` (two docstring sentences over 40 words), `tests/entities.py` (two rows of the learner register named guards that had moved) and `tests/typing_ruler.py` (two errors). `tests/entities.py` then still failed 1 of 3312 checks, "a stand-in on PATH wins in a bash -c under a BASH_ENV that re-prepends a toolchain (#2835)". It passed in the run before, its control arm is what failed, and this diff touches nothing it reads; the cause was not established, and this box's shell profile is the likely one. The three closures that lacked `silent_mode.py` are the batch's own import and are recorded here.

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
- `custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:472 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/boost.py:132 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/boost.py:132 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:536 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:914 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:914 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:994 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:994 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:999 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1119 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1119 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1203 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1241 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1647 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1653 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2808 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2813 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2943 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5076 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5076 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5091 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5091 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5091 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5094 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5671 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5671 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6669 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8713 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8875 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8881 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8881 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8979 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9109 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9222 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9224 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9391 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9562 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9562 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9635 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9836 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9846 CLAMP_DROP*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:10315 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:10374 GUARD_OFF`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:960 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:139 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:485 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:501 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:983 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:984 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:217 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:223 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:232 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:975 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:977 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:980 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:983 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1255 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1327 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1330 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1381 GUARD_OFF`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/sysid.py:2716 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2784 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2784 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2785 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:30 CONST`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL`: pinned by mutation-autofix
