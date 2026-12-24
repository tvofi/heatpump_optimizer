fix: admit every learner sample through the one freeze predicate, and carry learned state with its sensor (R12-SEAM-learners-admission-F)

Main b3809bfe1ab79c8c7047722d811c40d2c723494a and the heads of #4914 and #4908 are merged in; the readings below were taken before those merges, at the base 197f4dc99ba65d067d8679bf2585fd6625947284 and at `184f5c22`. Shape: ADR-R12-005, `learning_freeze` is the one predicate. Every finding was measured again at that base; none was already cured.

| finding | reading at the base | at this head | null control |
|---|---|---|---|
| D7-s2-03, charging offsets and coupling share fold before the freeze | 24 contaminated samples over 8 signals (finder: 37 over its own list) | 0 | a clean interval, an open window, away, a room source and a source owning the tank teach all three |
| D14-s3-04, coupling anchor behind the pending gate | a rate spans 1.0 h after a gap, or is lost | 0.5 h always | no gap |
| D7-s2-02, buffer cooling not a store sample | 1 sample while a source charges it | 0 | clean interval 1 |
| D7-s2-05, frequency map ignores reasons | 4 of 4 ignored | 0 | clean interval, open window, room source fold |
| D7-s2-04, aperture on a dead solar sensor | 1 sample | 0 | fresh sensor 1 |
| D2-s3-03, envelope from an estimate | 1 sample | 0 | measured heat 1 |
| D2-s2-02, valved cap read at the space COP | 37.8806 % false shortfall | 0 % | direct plant 0 %; a pump at 60 % still capped 40 % down |
| D2-s2-02, hot-water intervals in the envelope | 31.7140 % false shortfall (own 15 cells) | 0 % | space intervals 0 % |
| D2-s3-04 and the hot-water lead, sensor swap | 25 of 26 sensor and evidence pairs kept | 0 kept | an unchanged install keeps all 15 |
| D17-s1-02, house learner beside an element | 0 of 5 samples, backup or booster | 5 of 5 | no element 5; an unnamed element, or both at once, 0 |
| D14-s3-11, COP notice prices a month too early | a cost after half an hour | no cost under a day of settled hours | from a day on, the ledger's own scale |
| D14-s2-82, restart drops the open day | 13 of 20 cells differ; finder's harness -0.2 K | 0 of 20; 0 K | no restart |
| D6-s1-83 and duty-learner-not-restored | 5 quantities survive a restore | 0 | the four restored quantities of the harness |

The lead on `DhwProfileLearner.payload` reproduces: profile, standby rate and draws all survived a changed tank sensor. It is built here. The survivor 39de6bac (`cost_accuracy`) has its test.

What changed, and what each choice replaced:

- **One new kind, `Sample.STORE`**, for the buffer and for the supply's lift over a charged store. `Sample.PLANT` was refused: since #4843 a source that owns hot water refuses it, which would stop the buffer learner for good on such an install.
- **The frequency map** asks for a metered sample and takes every reason. This reverses a check from #781 that let external heat fold. The finding rules for every reason, and a store heated from outside raises the condensing temperature and so the kW per Hz. The check now states the opposite.
- **A changed sensor** (indoor, lower floor, outdoor, supply, buffer, tank) drops the evidence fitted on it before it is parsed, from the store and from a snapshot. One table, `fabric_learning.SENSOR_LEARNERS`, names what each sensor feeds; it replaces the two-entry heat-loss table. The heat-loss pair keeps its own void path. An existing check used an outdoor swap as its null control; its null is now a comfort-weight edit. An unreadable id voids nothing.
- **An element the pump names** is split off the draw: what exceeds the plan's ask is the element's, and the backup heater's part replays at a COP of 1. Treating the whole draw as compressor heat, the finding's perturbation, was refused: it books the element's kilowatts at the pump's COP.
- **The solar gate** stops the aperture alone. Gating the house learner's dark intervals too was refused: a sensor that goes quiet at night would then stop the only intervals that learner uses.
- **The COP notice** has a second text without a cost, in every language.
- **A snapshot** never brings back the room source's stored heat or the curve learner's open day: both belong to the present.
- **The open day** moved into `CurveLearner`, which now owns its streak and the day that decides it. It is stored when its verdict changes, not on every lower reading.

Combination matrix (D12): one check drives 72 setups over zones, valve, tank, meter and room source through a save and a load, with an unchanged setup as the null. `tests/golden.py` in drift mode against the base reports no drift, so nothing is claimed. `Architecture score: dS +0.0157 IMPROVES` against the base.

Texts corrected with the behaviour: `docs/how-it-works.md`, `docs/configuration.md`, `README.md` (sensor changes, open window, envelope, COP notice). The statements "every learner" (D6-s1-83, D6-s11-14) and "the house learners keep running" (D17-s1-02) are now true as written.

Root cause for D14-s2-82: `N-restart` is barriered, and its barrier did not see this. State (c): the detector was followed and did not produce the result. It enumerates entity actions and `async_` setters, so it holds state a person sets. The open day is learned state that a cycle writes, with no setter to enumerate. No detector is added, under the round's instrument freeze; the check here pins this one seam.

## Head

`ab86d4493bc50d3a1df6d2aaaa809ab3aca2e299`

Stacked on two pull requests that land first: #4914 at `3fc2b8a5ddc7066781cf9c03592201ec33379dec`, which holds #4908 at `da253ec1`. Until both are merged, this diff against main carries them too.

Three commits on the reviewed head `184f5c2283d17344659b54954fbc5a0c40ae9d8a`. The head commit merges `3fc2b8a5` without a conflict. `23c22b5d99e97b1c280d581b64eeede94b135b33` records one structure row. `a9550790016dc8bfae8ddbca5d4df4d15cd515d7` merges main b3809bfe1ab79c8c7047722d811c40d2c723494a, which brings #4845. Changed by hand in that merge:

- `coordinator.py`, `_fold_flow_lift`, the only conflict: this branch's two gates stay, and `interval_space_heat_kw` gets the tank's capacity as its third argument, as #4845 passes it at every other caller.
- `tests/features_model.py`, `_la_unplanned`: the stub for `HeatEnergyMeter.unplanned_charge` accepts that argument.
- `docs/configuration.md` and `docs/how-it-works.md`: the sentence that a changed sensor resets every learner fitted on it names its one exception. A room heat source keeps its learned surface coefficient and decay time when the indoor sensor changes: `fabric_learning.SENSOR_LEARNERS` holds no room source entry, and `boost.restore_room_source` compares no sensor.

## Mutation proof

`PYTHONPATH=tests:tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 197f4dc99ba65d067d8679bf2585fd6625947284...HEAD --mutant '<below>' --cmd 'python3 tests/features_model.py'`, taken at 64b916d23cf2cfe1e6101aebd699fa7773acc864. The lines it names are unchanged since:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:5630 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (D7-s2-02)
- `PROOF custom_components/heatpump_optimizer/learning_freeze.py:143 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (D7-s2-02, D7-s2-03)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:9064 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (D2-s2-02)

The same tool over the whole diff, with this branch's check block as the command: what survives is a docstring, an unused-import line, a return annotation, three `null=` declarations of the store and the triaged `1e-6` guard of `_capacity_caps`.

## Null control

The base 197f4dc99ba65d067d8679bf2585fd6625947284 with this branch's check block run on it statement by statement: 15 of the 19 checks that can run there fail, and what the base lacks reads as an error. The four that pass hold at the base too: the mutation survivor's test, the edge of the tracking gate, a draw short of the plan's hot water, and an unread duty-switch record. The D7-s2-03 and D7-s2-05 readings were taken there with this block before two function signatures changed.

Finder harnesses, from `handoff/audit-r12-catchup-d14-m3m4` and `handoff/audit-r12-catchup-d6-m2`:

- `curve_restart.py` (sha1 690d01d0c0f407237805fb30057ec55133bcb5d6): -0.200 K at the base. At the head it is ported to the learner's own fields (sha1 43ce6e59f79a0688f6de86591c9e992676998612): 0.000 K.
- `findings.py --only learners_not_restored` (sha1 cf66a3a07f3abb98037f85e9ef6d22253dd9e4ad): 5 at the base, 2 at the head. The 2 are the duty switch, which the harness fills without marking it read; an unread record is left out of a snapshot on purpose. With that one flag set (sha1 2714f5e87a0e58d18610d69bb567ee49e30d0084): 0.
- The harnesses of D2-s2-02, D2-s3-03, D2-s3-04, D7-s2-02, D7-s2-03, D7-s2-04, D7-s2-05, D14-s3-04 and D17-s1-02 are on no ref this seat found. Their rows above are this branch's own checks, run at both ends. The D2-s2-02 valve reading equals the finder's.

## Figures

At the head, 2026-12-24:

- this branch's section of `tests/features_model.py`, run alone: ALL 32 FEATURE CHECKS (MODEL SEAM) PASSED
- `python3 tests/closure.py no-copies`: exit 0
- `python3 tests/structure.py --record`: the rows the merge driver summed are the rows measured, so nothing is left to record: `class_excess_loc` 16162, `max_class_loc` 7298, `module_excess_loc` 21277; at 3fc2b8a5 they are recorded as 16168, 7315 and 21314
- the whole scripts are left to a cloud run and to CI

## Red checks

- `mutation` (`tests / mutation`): predicted red until `mutation-autofix` pins the sites listed under `## Unpinned sites`. The cheaper detector exists and named them before the handoff: `tools/pr/ci_predict.py`, about a minute.

No pull request run has graded this branch. The scoped gate was run at `184f5c22`, every script green, and not again after the merge; `tests/stress.py` and `tests/harness_headers.py`, which measure the machine, are left to CI.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

## Unpinned sites

Every site below was applied to this tree with this branch's checks as the command, and each is killed by `tests/features_model.py`. The triage of `_capacity_caps`' `max(compute_cop(...), 1e-6)` is re-keyed to the edited line, its reason unchanged. 23 pins whose lines are gone are deleted.

- `custom_components/heatpump_optimizer/coordinator.py:532 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:992 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:992 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:997 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1239 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5099 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5099 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5114 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5114 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5114 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5117 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6707 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8941 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8947 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8947 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9054 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9184 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9299 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9301 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:10488 GUARD_OFF`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: pinned by mutation-autofix
