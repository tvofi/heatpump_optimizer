fix: the secondary sensors join the health record, and only a measurement is evidence (R12-SEAM-inputs-freshness-F)

stacked on 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742 (`handoff-wip/r12-stack-next`: main b3809bfe1a, #4908, the actuation step, #4909), as the orchestrator's note asks. Paths without a directory are under `custom_components/heatpump_optimizer/`.

Every finding was measured again at that base before anything was built.

| finding | at the base | at this head | null control, the same at both ends |
|---|---|---|---|
| D1-s2-11, secondary sensors two days silent on a polling source, missing from the stale list | 7 of 7 | 0 of 7 | live, or none configured: no problem, health `ok` |
| D6-s4-01/unavailable-input-pill, unavailable secondary inputs not published as a problem | 9 of 9 | 0 of 9 | a switched-off feature's dead sensors are not named |
| D1-s2-04, uses that keep the old value | floor return 1 of 1; irradiance 0, cured by #4855 | 0 | a live probe is read, 27.5 |
| D1-s2-78, invalid defrost states taken as a defrost | 3 of 3 | 0 of 3 | a live `on` exempts, `off` does not |
| D5-s4-07, hours of 24 in which `10:00-11:00, 20:00-24:00` names the wrong next window | 13 | 0 | windows ending at 23:00, `20:00-24:00` alone, `22:00-06:00` |
| D6-s11-07, cap of a 4 kW pump at 0.9 outside silent mode, draw 0.02 / 1.0 / 2.6 / 4.0 kW | 2.4 / 2.4 / 2.6 / 4.0 | 3.6 each | silent and running at 2.6 kW: 2.6 |
| D7-s3-05 fourth site, `_fold_away` with a boolean target | floor published as 1.0 °C | not published | 20 and 16: 16 and 20 |
| plan staleness after the clock is set back 0 / 1 / 60 / 1440 min | 100 / 100 / 160 / 1540 min | 100 each | the steady clock is the first figure |
| external heat with the meter unread and nothing commanded, tank warming | believed after three samples | never | meter at 0: believed after three samples |
| #4490, the peak guard's meter event stamped ahead or three hours old on a polling meter | folded, 3.0 kW | refused | live 3.0, exporting -2.0, watchdog off 3.0 |
| step times worked out for the humidity and snow overlay, without Open-Meteo | 96 a call | 0 | with it the overlay reads the same steps |

**Not built, because the parent already cured it by its approved rule:**

- **D1-s2-03.** With the cycle's reader a polled source that is stale and one stamped ahead are both refused. A source that reports only on change keeps its value, which is ADR-R12-002's rule for power and frequency.
- **D1-s2-77.** The same: a polled fee or export price a month old, and one stamped ahead, are refused. An on-change one a month old is accepted, because a fixed fee entity does not change. The finding's own two-hour limit would refuse that and is outside the approved design.

What changed:

- **Health.** `inputs.record_secondary` records the inputs that the solve, the settlement and the frequency map read with readers of their own: cold-water inlet, buffer room, indoor humidity, compressor frequency, live fee, PV production, export price and forecast list, and the second source's cost and availability. A sensor counts only where its feature is on. One that reports on change and rests on a value (a solar meter at 0 W all night, a still plant room, indoor humidity) is stale for its reader and no published problem, by the rule the pushed pump flags already have; `problem_inputs` now leaves those out too, as its docstring says. A solar meter whose integration goes `unavailable` at night is named, as any unavailable input is. The forecast list shares one key, so its first dead entity stands for it.
- **Peak guard.** The meter event's own state passes the reader's gates, the one read #4855 left of #4490. It is the second commit.
- **Silent ceiling.** A draw measures it only while the capacity-limited entity reads on and the draw is at least half the pump's minimum power, the threshold that already separates a run from standby. A flag pushed once at the start of the window counts until it changes; a polled flag that stopped does not. The what-if's snapshot carries that entity.
- **Night windows.** A whole day, which the pump's registers cannot hold, is skipped as the next window, and a row of it alone is shown as not enforced. Before, the plan capped it and nothing was written.
- **External heat.** "Compressor off" needs a measurement: the meter, else the frequency sensor. Unknown is neither a confirmation nor a release. A rise past what the pump can deliver is still evidence.
- **Text, in the same change.** The detector's help text in `strings.json` and six languages, `docs/configuration.md`, and the docstrings of `quiet_windows.py`, `external_heat.py` and `sensor.py`. D6-s11-07's action text, that a measured silent-mode ceiling replaces the fraction, is now what the code does.

**For the reviewer and tvofi, two behaviour changes a user can notice:**

1. **Detection without a meter or frequency sensor gets narrower.** Such an install no longer detects a fire from a tank that warms while the plan is idle, only from a rise faster than the pump could deliver. This is what the actuation-feedback carry asks for. An explicit stove entity works as before.
2. **An existing check was rewritten, not only extended.** `tests/features.py` said the silent switch's reading is not an input to the plan's ceiling. D6-s11-07 cannot be fixed without knowing whether the pump is silent. The new check keeps the protective half: whatever the switch reads, the window's cap is never dropped. With the fraction left at 1.0 and the pump not silent yet, no cap is planned for a window ahead, because nothing measures it.

Alternatives and why each lost: judging silence by the clock instead of the flag (wrong during a boost and when the switch fails), reading a draw under the 0.6 floor as no measurement (drops the ruled floor on a measured figure), and a side effect in the plan-age getter (adds a cut between seams).

**Behaviour per supported setup.** One check in `tests/features_inputs.py` drives floor return, inlet and frequency sensor lost, live and unconfigured on each.

| setup | inputs lost | inputs live | not configured |
|---|---|---|---|
| no hot water, one zone | all three named, no floor value | read, 27.0 | nothing said |
| separate tanks, one zone | same | same | same |
| separate tanks, two zones | same | same | same |
| combi tank | same | same | same |
| hybrid | same | same | same |
| several rooms | same | same | same |

Text rule: of the findings that share these files, D6-s4-01's pill row and D5-s4-07's comment at `silent_dropped` are written to the behaviour here. The sentences named by D5-s4-03, D5-s4-04, D5-s4-06, D5-s4-11, D5-s4-13 to D5-s4-15, D5-s5-03, D5-s5-13, D5-s5-14, D5-s8-04, D5-s9-01, D5-s9-02, D6-s6-12 to D6-s6-14, D6-s8-01, D6-s9-01, D6-s10-01, D6-s11-14, #4532, #4376, #4519, #4522, #4387, #4388 and #4527 were not checked one by one here; they stay with their text groups.

## Head

`e586a2f4d44a44230c9330d79f0d7f6b22e9503f`

## Mutation proof

`PROOF custom_components/heatpump_optimizer/quiet_windows.py:336 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

By hand, each alone in its own copy of the tree against `tests/features_inputs.py`: 44 mutants of the added lines, 43 killed. Three survivors of the first pass got a check of their own (which frequency entity is judged, the release by a running pump, and the entity list leaving out a quiet reading). The one left rounds a window's end between whole minutes, which the window grammar cannot produce.

## Null control

The base's production code with this branch's test files: `tests/features_inputs.py` is red on 21 of the group's checks and green on its live-input controls. Six of its lines were adapted for that run, because the base lacks `not_ahead`, `compressor_on`, `pump_idle` and `record_secondary` and walks the step times in `coordinator.py`. `GOLDEN_MODE=drift` against the base: no unclaimed drift, so an install that sets none of these keys plans the same.

## Figures

- RESULT seams=46 flagged=14, the same at the base: `PYTHONPATH=tests/hastub:custom_components python3 tools/audit/classes/n_staleness.py`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff 740a5e5f5e`
- no budget raised; `class_excess_loc` 16146 -> 16143, `module_excess_loc` 21296 -> 21291: `python3 tests/structure.py`
- 31 unpinned sites: `python3 tools/pr/ci_predict.py --base origin/main`
- ALL 241 FEATURE CHECKS (inputs) PASSED: `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`
- ALL 6487 FEATURE CHECKS PASSED: `PYTHONPATH=tests/hastub python3 tests/features.py`
- ALL 3301 ENTITY CHECKS PASSED: `PYTHONPATH=tests/hastub python3 tests/entities.py`
- ALL 277 FEATURE CHECKS (ACTUATION SEAM) PASSED: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`
- NO UNCLAIMED DRIFT: 57 scenario(s) checked against 740a5e5f5e, at the first commit: `GOLDEN_MODE=drift python3 tests/env_drift.py --all 740a5e5f5e`

## Unpinned sites

The sites `tools/pr/ci_predict.py` lists, each left for `mutation-autofix` to record:

- `custom_components/heatpump_optimizer/coordinator.py:2587 CMP_BOUND`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2587 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7581 CLAMP_DROP`: killed by `tests/dst_checks.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7581 RETURN_DEL`: killed by `tests/dst_checks.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:108 BOOLOP`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:108 CMP_BOUND`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/drift.py:108 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:250 BOOLOP`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:250 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/external_heat.py:184 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/external_heat.py:185 CMP_BOUND`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/external_heat.py:186 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/external_heat.py:188 CMP_BOUND`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/external_heat.py:188 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/external_heat.py:405 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/external_heat.py:448 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1531 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1533 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1549 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1551 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1554 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1559 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:243 BOOLOP`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:243 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:271 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:336 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:404 BOOLOP`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:404 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:432 GUARD_OFF`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:438 CMP_BOUND`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/running_signal.py:105 RETURN_DEL`: killed by `tests/features_inputs.py`; pinned by `mutation-autofix`

## Red checks

- `mutation` (`tests / mutation`): predicted red until `mutation-autofix` pins the sites above. The cheaper detector exists and named them before the handoff: `tools/pr/ci_predict.py`.
- `tests/doc_claims.py` (the comment ratchet): red on this branch and, with the same line, on the base 740a5e5f5e alone. One comment of `tests/features_plan.py`, "What the live half never reads", grew past 40 words there. This group does not touch that file. The cheaper detector is `python3 tests/comment_ratchet.py`, seconds, at no standing cost.
- Not run here and left to CI: `tests/stress.py` and `tests/harness_headers.py`, which need the machine to themselves, and `tests/arch_score.py`, which takes every core. The scoped run's other scripts are green: the two long ones and the reader's own at the second commit, the rest at the first, whose production code differs only in the peak guard's handler.
- From the history of the stacked base, not from this head: `arch-score / arch-score`, `governance / wave-script`, `tests / closures`, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `tests / nightly-status` and `tests / replay` each concluded red on some of the 99 commits between main and this head. This group's two commits have had no CI run. Those reds belong to #4908, the actuation step and #4909 and were not traced here. The cheaper detector for this head, `tools/pr/ci_predict.py`, predicts no closures, fast, governance or instrument red for the merge with main.

## Forward-carry

`none`

## Friction

`none`

## Approval

`n/a: no policy file is changed by this group`. The diff against main shows `dev/governance/dimensions/D15.md` because the stacked base carries #4909, which edits it and where it is approved.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
