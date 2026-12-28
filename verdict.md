Fix review: blocked e4261c786f00a360a6ae8411ae711f7bcc11da11 merge-conflict-regression: coordinator.py:4486 drops _live_reader fallback (8 mypy errors, AttributeError on reader=None) and dhw_charges.py:655 duplicates hold_steps shadowing store.limited with store.combi (1 mypy no-redef error)
bus-nonce: 64cbc82b0a6e5615b7d374f9c4517a03

Round: stack review of #4951 (ee96147bce) pre-stacked onto D2 r9e (4415064ab4) + #4970 (bd8a6dacd5); tip e4261c786f00a360a6ae8411ae711f7bcc11da11.

## Blocking findings

1. `custom_components/heatpump_optimizer/coordinator.py:4486` (introduced by merge commit `ba7b69f92e`, `#4951` onto `90823840bc`):
   - `90823840bc` kept `def _update_external_heat_detection(self, reader: InputReader | None = None) -> None:` with `reader = reader if reader is not None else _live_reader(self)`.
   - `ee96147bce` tightened the signature to `reader: InputReader` and removed the `_live_reader` fallback.
   - The conflict resolution in `ba7b69f92e` kept `reader: InputReader | None = None` and dropped the `_live_reader` fallback.
   - Impact: calling `_update_external_heat_detection()` with its default `reader=None` raises `AttributeError: 'NoneType' object has no attribute 'read'`. Pinned `tests/typing_ruler.py --mypy` (`mypy 2.4.1`, `homeassistant-stubs 2026.9.3`) fails with 8 new errors: `union-attr` at lines 4495, 4496, 4505, 4506, 4507, 4514 and `arg-type` at lines 4502, 4504.
   - All in-tree callers currently pass `reader`. Fix: either remove `| None = None` or restore `reader = reader if reader is not None else _live_reader(self)`.
   - Evidence: `ev/typing_ruler_mypy.txt`, `ev/repro_merge_defects.txt`, `ev/remerge_ba7b69f92e.txt`.

2. `custom_components/heatpump_optimizer/dhw_charges.py:655` (introduced by stack base merge commit `90823840bc`, `#4970` onto D2 r9e `4415064ab4`):
   - Conflict resolution kept two top-level `def hold_steps(store: DhwStore, dt: float) -> int:` definitions:
     - line 203 (from `4415064ab4`): `return math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt) if store.limited else 0`
     - line 655 (from `bd8a6dacd5`): `return math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt) if store.combi else 0`
   - Impact: line 655 silently shadows line 203 at runtime, reverting `store.limited` to `store.combi` (`hold_steps(limited=False, combi=True) -> 2`, `hold_steps(limited=True, combi=False) -> 0`), affecting callers in `dhw_planner.py` (lines 520, 644, 728) and `dhw_charges.py` (line 664) on combi plants where `zone_bypasses_valve(self)` is true. Pinned `tests/typing_ruler.py --mypy` fails with `dhw_charges.py:655: error: Name "hold_steps" already defined on line 203  [no-redef]`.
   - Evidence: `ev/typing_ruler_mypy.txt`, `ev/repro_merge_defects.txt`, `ev/remerge_90823840bc_dhw_charges.txt`.

## RESULT lines

RESULT typing_ruler errors=9 recorded=0 delta=+9 fail=4/12
RESULT typing_ruler arg_type=2 no_redef=1 union_attr=6 type_ignores=0
RESULT structure_ratchet passed=25/25 raises=0
RESULT guard_pins passed=670/670
RESULT card_drift moved_claimed=49 identical=1
RESULT emitter_coverage levels=236 unplaced=0
RESULT card_archscore dead=0 clone_copies=38 rule_copies=12
RESULT merge_tree_origin_main rc=0 tree=861d130ba8ef841f2e6a03d3b63752a6fa9d4714

## Notes

Note: store-validation: custom_components/heatpump_optimizer/emitter_evidence.py:293 load() does not bound position to [0.0, 1.0]; out-of-range stored values clamp to the nearest GRID index (99.0 -> 1.0 / index 10, -5.0 -> 0.0 / index 0).
Note: docstring-drift: custom_components/heatpump_optimizer/mixing_valve.py:77 flow_needs_two_zone docstring describes coordinator refusal and model field as matching, while coordinator.py:6541 passes params.several_zones and thermal_model.py:1181 passes values["two_zone_enabled"] (valve_flow_set and emitter_evidence are both gated off when nzone_active is True).
Note: merge-base-drift: origin/main (b1664ef07e3fa44f15db86339a46a1a063e71bfd) is ahead of the stack merge-base (4b559714ef6ed1d2aa1876036241ed89a947bfb3); git merge-tree --write-tree origin/main HEAD exits 0.
Note: scope-limits: full GATE_SCOPE=auto tests/run.sh, tests/entities.py, tests/features*.py, r12_charge_flag.py, r12_emitter_null.py, r12_emitter_rows.py, ci_predict.py wiring/agreement/no-recording/left-inert/inert-siblings, and tests/card.mjs (timed out under concurrent host load after plan_view.py and guard_pins.py passed) were not run to completion.
Note: visual-check: inspected committed P17 PNGs and docs/img/card/process-card-light.png (not re-captured locally); .pv-laddomat frame and delta readout removed, circulation pump pipe meets pump vertically, dark and mobile match baseline.
