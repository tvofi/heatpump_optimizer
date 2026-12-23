Fix review: blocked dd42e81ccac9f774cf0dc654fcc17946874ed425 merge-conflict: tests/features_frozen_budgets.json conflicts with main 0f2e930cbd

bus-nonce: 46d57911065374a8540c29f0335844fb

First review round, full scope, from a detached worktree at the head. All seven issues are fixed on their own finder's harness, every production site but one behaviour-neutral line is held by a check that goes red without it. The only block is a one-line conflict that main's #4860 introduced during this review. This replaces the `merge` verdict in commit `0200533e70` on this ref, which called the merge clean from a check made before main moved.

## Block

- `git merge-tree --write-tree origin/main` exits 1 on main `0f2e930cbddc3760ee70303740ea849630bfac27` (#4860, merged 10:20 UTC on 2026-12-23), and GitHub reads the pull request as dirty. The one conflicting path is `tests/features_frozen_budgets.json`, and the one conflicting line is `lines`: 106191 here, 106224 on main.
- Resolution, tried in a scratch merge and not pushed: `"lines": 106190`, the merged `tests/features.py`'s own count. With it `features_freeze.py --check`, `structure.py` (class_excess_loc 16362, module_excess_loc 21511), `features_inputs.py`, `features_model.py`, `features_surface.py`, `config_flow_steps.py` and `env_drift.py --claims-only` all pass on the merge.
- No production, test or harness change is asked for. The next round is this resolution and the live checks.

## Findings

- After an upgrade, heat-loss evidence that was fitted on a pump-estimated heat (stored basis `measured_heat`) is kept and read as `metered`: `heat_loss_basis_voids('measured_heat', 'metered')` is False and `reanchor_learned` returns None. Main keeps the same evidence too, as `measured_heat`. Carry: dismissed: no regression against main
- `module_excess_loc` falls by 2 only because `TWO_ZONE_FIELDS` now holds two keys per line. With one key per line, as on main, `tests/structure.py` reads 21520 against the old budget of 21519 and fails. The pairs group upper with lower and match `FLOW_HEAT_KEYS` in the same file, and the predicate rewrites are real simplifications, so this is a limit of a physical-line metric and not a defect of the change. Carry: dismissed: known property of a physical-line count; the grouping is house style and the production logic is simpler
- On a plant too small for its house, the plan reports a negative saving at equal cost (probe: cost 72.568, baseline 72.568, saving -30.865). The `direct_flow_carnot` golden now shows it (-58.29) because #4445 turns two-zone on there. Main gives the same three figures once two-zone is set to On, so the reporting is older than this diff. Carry: dismissed: pre-existing on main, unchanged by this diff
- ADR-R12-004 refuses "flip each flag in the flow that saves it", and #4433 does store `dhw_enabled=True` on a save. The body raises this under Design notes. The decision and the predicate both live in `thermal_model.py` (`dhw_windows_save_updates` asks `dhw_enabled_from_config`) and the flow only merges the answer, so the ADR's reason, a second owner, does not arise. Carry: dismissed: departure raised in the body, one owner kept
- Unpinned mutant: `coordinator.py` `_async_earn_heat_basis` reading `measured_heat` instead of `metered_heat_basis` survives `tests/features.py`. It is behaviour-neutral: driven on a pump-estimate plant (`ev/probe5.txt`), it re-anchors `metered` to `metered` and writes the store once more, while `heat_loss_basis` still refuses the estimate and the only other reader of `earned` needs a heat counter. The body's reading for this line is an in-memory one, not a check. Carry: dismissed: no learned value or basis depends on it; #4671's behaviour is held by the `heat_loss_basis` mutant

## Evidence

Finder harnesses, run by this reviewer at base `d61fb33c08` and at the head (`ev/D*.txt`):

RESULT D12-k1 advisor.py: phantom_rows 10 -> 0
RESULT D12-k3 k3_A_switch_submin.py: climate_switch_only_mild 4 (0.835 kWh) -> 0 (0.000 kWh); null_all_features 0 at both ends
RESULT D17-k1 zone_auto.py: not_turned_on 2 of 5 -> 0 of 5
RESULT D17-k1 b1_prefill_dhw_windows.py: dhw_planned 0 -> 1, hot_water_page_dhw_planned 0 -> 1
RESULT D17-k1 flow_curve_one_zone.py: curve_delta 0.00 K -> 13.88 K; valve_branch_delta 34.14 K at both ends
RESULT D2-k3 power_estimate.py: pump_estimate basis measured_heat -> metered, samples 0 -> 500; metered and power_estimate arms unchanged
RESULT D3-k1 thermal_model_168_GUARD_OFF.py: flat at both ends by design (a test gap); the mutant reads [] and 30.512 degC. Its companion is mutant m9 below.

Mutants (reviewer-built, `ev/mutants.diff.txt`, `ev/mutants.results.txt`), one worktree each:

- #4588 `can_duty_cycle` back to switch plus set-point: killed by `tests/features_inputs.py`
- `learner_unmetered` without its switch-alone arm: killed by `tests/features_inputs.py`
- switch-alone arm lets a declared on/off switch through: killed by `tests/features_inputs.py`
- #4445 heat-loss keys out of `TWO_ZONE_FIELDS`: killed by `tests/features_model.py`
- #4431 direct curve back to the zone sum: killed by `tests/features_model.py`
- #4671 `heat_loss_basis` on `measured_heat`: killed by `tests/features_model.py`
- #4671 estimate flag ignores a heat counter: killed by `tests/features_model.py`
- #4716 no-spec guard off: killed by `tests/features_model.py`
- #4433 Pre-fill does not enable hot water: killed by `tests/config_flow_steps.py`
- #4433 Hot water page does not enable it: killed by `tests/config_flow_steps.py`
- #4433 Pre-fill without `explicit`: killed by `tests/config_flow_steps.py`
- #4433 untouched defaults not dropped: killed by `tests/config_flow_steps.py`
- #4433 `_omit_unstored_defaults` back to the old presence rule: killed by `tests/config_flow_steps.py`
- #4585 lower-floor probe ungated: killed by `tests/entities.py`
- #4585 hot-water probe ungated: killed by `tests/entities.py`
- #4585 probe counted in its own presence answer: killed by `tests/entities.py`

Other checks at the head:

- Golden drift, `tests/env_drift.py --all`: no unclaimed drift over 57 scenarios, 57 fixtures current. The six `coord_*` fixtures and `direct_flow_carnot` are the seven claims. This box counts 819 moved leaves on `direct_flow_carnot` where the claim says 818.
- Learner freeze, own 384-cell table: 0 cells differ from main; `levels_clamped` differs on 12, all with a switch and no set-point. The body's 768-cell table has one more axis, which this table does not carry.
- D12 cells, own table of 360 (control surface, zone, hot water, valve, modulation): the clamp moves only for a switch alone, two-zone only where a floor's loss is saved on Automatic, the one-zone curve only without a valve, and the learner freeze nowhere. On a valved plant the curve moves only where two-zone turned on.
- #4431 class: a one-zone plan is identical for floor losses 0.08/0.07 and 0.3/0.3, at both ends, so no other one-zone read in the solve uses them. The curve stays under its reference in that probe, so the priced lift itself is shown by flow_curve_one_zone.py above.
- #4433 class: the options paths that can store `dhw_windows` are the Hot water page and Pre-fill, both covered. The assistant does not offer the key, and `apply_schedule` drops it on an entry without hot water.
- Passing here: `features_inputs.py`, `features_model.py`, `config_flow_steps.py`, `structure.py`, `class_ratchet.py`, `guard_pins.py`, `features_freeze.py --check`, `env_drift.py --claims-only`.
- Also run whole here: `entities.py` rc=0 secs=1321, `features.py` rc=0 secs=1446.
- The head merged cleanly with main `733cc7fc7f` when the review began; see Block for main now. VERSION, manifest and notes heading untouched.
- Not re-taken: the body's stress ratios, the solver-work comparison over 37 cases, the 24-hour fire table and the architecture score. The arch-score check is green at this head.
- CI at this head, read 10:21 UTC on 2026-12-23: `classify` still prints WAIT with `gate` pending after about 50 minutes of polling. Green: `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / browser`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 4/4)`, `tests / replay`, `tests / typing`, `tests / coverage`. Still running: `tests / coverage-ratchet`, `tests / lane-proofs`, `tests / graders-head-copy`, `tests / closures`, `tests / mutation-pins (5)`, `tests / mutation-pins (2)`, `tests / mutation-pins (1)`, `tests / mutation-pins (3)`. Failed: `gate`, `tests / mutation`.
- `tests / mutation` is red at this head on 23 unpinned sites (660 against 637). They are exactly the 23 the body lists under Unpinned sites. `mutation-pins` is recording them now, and its commit would move the head.
- Cloud seat limits: the review packet refused `head-ready` and `required-red`, because its GraphQL read is not available here and `gate` had failed. The CI state above comes from the REST API and `classify`.
