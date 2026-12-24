fix: a raw value or a clock stamp is read by its one owner, and a set-back clock no longer lengthens a hold (R12-MOVE-M1-INPUT-BOUNDARY)

stacked on 324ee832aae81a54ce0133ea46cbb16ec9301b94 (`handoff/r12-batch-a`), not on main. Design: `design/m1-input-boundary` at ba2e807090f9d403c4aad30f9fc6647e69dd685a, approved at `design-verdict/r12-m1-input-boundary` 14f996af834c2c3e188f4df42ba66b3e7d314e92. Paths without a directory are under `custom_components/heatpump_optimizer/`.

Every finding was measured again at the stacked base; none was already cured there.

| finding | at the base | at this head | null control, the same at both ends |
|---|---|---|---|
| D1-s2-10, confidence after a 60 min step back | 1.6667 | 1.0 | 1.0 at 0 min, 0.6667 at 30 min |
| D1-s2-79, summed age error over both 2026 clock changes | 120 min | 0 | a January hour reads 60 min |
| D1-s3-84, booleans kept of `[true, false]` | 2 | 0 | `["1.5", "2"]` keeps 2 |
| D7-s3-05, checks that take a boolean, of 4 | 4 | 1, `_fold_away` in `coordinator.py`, left out by ruling | `("5", 5)`, `(5, 5.0)`, `(True, True)` stay the same setting |
| D14-s3-93, one cycle without a pump-heat reading, judge's plant | 6.38 -> 0 kWh, fire share 0.29 -> 1.00, 6.09 kWh excess free heat over 6 h | 6.38 kWh and 0.29 kept, 0.17 kWh | no gap: 6.81 kWh; separate tanks: 0 kWh and share 1 |
| siblings, minutes to act with the clock set back 60 min | `allow_on` 70, `_probe_waits` and `_fit_waits` 10140 | 10, 0, 0 | steady clock 10, 10080, 10080 |

The 0.17 kWh left on D14-s3-93 is what the judge's own perturbation leaves too: the one cycle's coupling is not credited while it is unknown. The design's note read 0.00 at an older main.

What changed:

- **Values.** `const.finite_float` stays the one owner of "a finite number or refused". `const.typed_number` is new beside it, for the two seams that read neither text nor numpy scalars: the hot-water inlet and the step of `_on_grid`. The weather parser calls `finite_float`. `_same_setting` counts a boolean against a number as an answer. `_on_grid` leaves a value alone on a NaN step, where the base raised ValueError.
- **Ages.** `state_age` subtracts instants through `drift.utc_instant`.
- **A clock set back.** The external-heat fade and the cut-off's hold restart, so neither outlasts its window. A probe or fit stamped ahead of the clock is no run. The weather refresh goes out at once.
- **Provenance.** `valve_store.wood_coupled` tells "no coupling" from "not known". A joined tank keeps its split and its anchor through a missing reading.

**Departure from the note, raised here.** The spike's `_split_wood_energy` wrote two fields of the detector's state from outside its owner. `tools/audit/archscore/score.py` read that as `shared_inplace_writes` 0 -> 2, dS -8.6269, inadmissible. The function keeps its name, place and behaviour, but now returns the split and the detector assigns it.

Alternatives and why each lost are in the note: a new boundary module (a second owner of one rule), one more `isinstance` per site (the state that produced these findings), and one shared clamped-clock helper (the right answer after a step differs per site).

**Unbuilt, open carries of this group:** D1-s3-05, D1-s3-08, D1-s3-77 and D1-s3-83 have no section in the finding texts at `design-input/r12-finding-texts` 270ae5a772. The group's Carry 1 (text rule): no sentence that D5-s4-05, D5-s4-20, D5-s8-04, D5-s8-09, #4387, #4388, #4389 or #4393 describes is changed. Carry 2 (D14-s3-93) is built. Carry 3 (`coordinator.py` left out) is kept.

Combination matrix (D12), the approved design's rows this diff reaches:

| setup | behaviour | checked by |
|---|---|---|
| null control: optional keys absent | no changed branch is reached | `tests/env_drift.py --all` against the merge base: no unclaimed drift |
| hot water on, inlet sensor absent or present | the mean, or the reading; None, NaN and a boolean give the mean | `tests/features_inputs.py` |
| wood tank joined to the buffer | the split is kept through each of the four missing readings, and through two hours | `tests/features_inputs.py` |
| wood tank separate | no pump-origin energy, share 1, with or without a gap | `tests/features_inputs.py` |
| external heat fading | the same fade; restarted after a step back | `tests/features_inputs.py` |
| Open-Meteo on | the same series; booleans dropped; refresh after a step back | `tests/open_meteo.py` |
| pump switch and room thermometer, cut-off | the same hold; at most `MIN_OFF` after a step back | `tests/features_actuation.py` |
| experiments on | the same clocks for past stamps; one ahead of the clock does not wait | `tests/features_actuation.py` |
| options and assistant forms | a boolean against a number is an answer, else unchanged | `tests/config_flow_steps.py` |

Sibling sites. The two step-back commands of the design ref, read again at the base: `proto/elapsed_window.py` lists 60 open comparisons (57 at this head), `proto/elapsed_across.py` 17 at both. The design counted 57 and 19 at an older main. Of the 60, this diff covers 5 (`allow_on` and `_probe_waits` correct the stamp itself, so they stay listed), 8 are without fault and 47 are carried. Of the 17, 11 are without fault, 1 and 5 are carried. These replace the note's counts.

Reachability: Home Assistant stamps states in UTC and no writer in the tree sets a boolean inlet or grid step, so D1-s2-79 and D7-s3-05 close contracts, not wrong values seen today.

## Head

`f07477bfd77220a2243e3d0b3e582499d7c6aa5b`

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 324ee832aae81a54ce0133ea46cbb16ec9301b94...HEAD --mutant '<below>' --cmd '<the script it names>'`:

- `PROOF custom_components/heatpump_optimizer/inputs.py:279 LINE_REVERT: killed by tests/dst_checks.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sysid.py:1401 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/sysid.py:1469 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/config_flow.py:2563 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/external_heat.py:298 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

By hand, each in its own copy of the tree, 30 mutants: 27 of the design's targets against the five changed scripts, 3 of the memo guard of `dhw_inlet_reference` against its block of `tests/features.py`. Four survived the first pass. Three now have a check of their own (the boolean half of `typed_number`, the joined-tank half of `_split_wood_energy`, the two-tank half of `wood_coupled`). The fourth converts only one operand of `state_age`, which gives the same age, since Python subtracts two different time zones as instants; leaving both unconverted is killed.

## Null control

The stacked base with this branch's test files: `tests/features_inputs.py`, `tests/features_actuation.py`, `tests/dst_checks.py`, `tests/open_meteo.py` and `tests/config_flow_steps.py` all exit 1, on the new checks alone. `tests/features_inputs.py` stops there at the missing `_split_wood_energy`, and `tests/config_flow_steps.py` at the base's ValueError on a NaN step. On 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742, before the first of those two was written, five new checks of `tests/features_inputs.py` failed.

Harnesses, run at both ends of the table. The four finders' own are on no ref, so `probe.py` rebuilds their metric lines:

- `proto/probe.py` (sha1 db6615214db014ba2e940dd8c579e7015871740f), `proto/step_back.py` (sha1 b1733f0c0a563a7813a70934d99a71cd2e077823) and `proto/provenance_gap.py` (sha1 3b9e81f4701954b051128fb4d065a5dd9049c486) at the design ref.
- `harness/judge_unregistered.py` arm `s3_03` (sha1 d6b3b937fed59e20157a7d5c9b168d83acc79ea3) at da482b32d7 of `handoff/audit-r12-judge-unregistered`.

## Figures

- P1 seams flagged, base 73, head 70, recorded in `dev/audit/config/class_ratchet.json`: `python3 tools/audit/classes/p1_nonfinite_input.py`
- `Architecture score: dS +0.0000 NULL`: `python3 tools/audit/archscore/score.py --diff 324ee832aae81a54ce0133ea46cbb16ec9301b94 HEAD`
- No budget is raised; `class_excess_loc` falls by 3: `python3 tests/structure.py`

## Red checks

- `mutation` (`tests / mutation`): predicted red until `mutation-autofix` pins the sites under `## Unpinned sites`. The cheaper detector exists and named them before the handoff: `tools/pr/ci_predict.py`.

No pull request run has graded this branch. The scripts this diff's own scope names were run here at bbb77a60746dc860b4153c3e675dd4dc0fa0e24d. All are green but two. `tests/typing_ruler.py` refused the memo key's annotation; the one commit after that head corrects it, and `tests/typing_ruler.py`, `tests/features_inputs.py` and `tests/structure.py` are green at the head above. `tests/entities.py` fails 1 of 3312, the check of a stand-in under a BASH_ENV (#2835), which reads the shell it is started from: run alone, it gives the same reading on the stacked base and at this head, red in an empty environment and green in the session's own. Against main the gate reads `MODE: FULL`, because the stacked base edits `tests/closure.py`; that run, with `tests/stress.py` and `tests/harness_headers.py`, is left to CI.

## Forward-carry

- New since the note, and one-sided: the second bound in `classify` of `dhw_learning.py`, and `_send_again` in `pump_arbiter.py`; `_leased` there is now `_lapsed`. They join the 45 the note lists by name, and `_close` in `heat_energy.py` is still the first to take, since it gives a learner a wrong number. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-CLASS-CLOSE-PRODUCT; reported to the orchestrator for that brief
- New and without fault: `_decide` and `_write_persistent_target` in `heat_curve.py` against `NOT_HELD_RETRY_S`, whose comment means the wall clock, and `_is_falling` in `dhw_learning.py`, a rate. Carry: dismissed: no fault in either
- `_plan_is_stale` and `_fold_away` in `coordinator.py`, the second being the last site of D7-s3-05. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-SEAM-inputs-freshness-F; reported to the orchestrator for that brief
- `store._number`, `drift._finite_floats` and `assistant._validate_number` raise OverflowError on an integer of 400 digits; whether storage can deliver one is not measured. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-CLASS-CLOSE-PRODUCT; reported to the orchestrator for that brief
- D1-s3-05, D1-s3-08, D1-s3-77 and D1-s3-83 are unbuilt for want of a text. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-MOVE-M1-INPUT-BOUNDARY; reported to the orchestrator for that brief
- `design/learners-sysid-f` changes the one-hour limit inside `account_provenance`. Whichever merges second passes the limit through and runs both harnesses again. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-MOVE-M1-INPUT-BOUNDARY; reported to the orchestrator for that brief

## Approval

This diff touches no policy file. `dev/governance/dimensions/D15.md` comes with the stacked base and is pending the approving review of `@tvofi` there. No approval is claimed here.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

## Unpinned sites

17 pins and one survivor row whose lines are gone are deleted. `external_heat.py` `_decay` CMP_BOUND is equivalent and triaged under `tests/mutation_ledger/survivor_triage/`.

- `custom_components/heatpump_optimizer/config_flow.py:757 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:757 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2563 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/const.py:1619 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/const.py:1619 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/early_cutoff.py:209 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/external_heat.py:298 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/external_heat.py:308 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/external_heat.py:308 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/external_heat.py:310 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/external_heat.py:599 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:279 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:203 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:203 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:327 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/open_meteo.py:327 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1401 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1469 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1469 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:843 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:843 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:150 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/valve_store.py:159 GUARD_OFF`: pinned by mutation-autofix

The rest are added by the stacked base, not by this diff, and leave the list when that base lands:

- `custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:993 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:993 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:998 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1240 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5115 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5115 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5130 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5130 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:5133 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6718 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8940 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8946 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8946 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9053 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9183 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9298 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9300 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:10485 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: pinned by mutation-autofix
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
- `custom_components/heatpump_optimizer/store.py:961 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:963 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:966 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:969 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1241 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1313 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1316 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1367 GUARD_OFF`: pinned by mutation-autofix
