# R12-TEXT-comments-production 16-item carry disposition (6b38828d)

- Base: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- Handoff ref: `refs/heads/handoff/r12-carry-comments-production` at `52639976ba912159369cc8ee5140b623c05d084a` (fix `e17c3910b5103863bfc046458c4fec2764419582`, budget re-record `52639976ba912159369cc8ee5140b623c05d084a`)
- Counts: already-fixed=8, deferred-owner-group=2, fixed=4, partially-fixed=2 (total=16)

| # | Carry item | Disposition | Evidence at `5316ce3584` / action |
|---:|---|---|---|
| 1 | round12 register D14-s1-05 | `partially-fixed` | 557 comment_ratchet.long_units across 67 production .py files at 5316ce3584 (down from 1037 at baseline; #4957 cleared 30 units in 8 modules). This handoff clears 1 unit in store_schema.py (2 -> 1); 556 remain open across 67 production .py files (top: optimizer.py 66, coordinator.py 61, thermal_model.py 45, const.py 40, config_flow.py 31, sysid.py 30). |
| 2 | round12 register D5-s2-02 | `deferred-owner-group` | docs/architecture.md:374 still lists currency among module-level homeassistant importers, while currency.py:21-22 imports HomeAssistant only under TYPE_CHECKING. R12-TEXT-comments-production edits no file under docs/; belongs to docs owner group (R12-NZONE-CARD-DOCS / R12-TEXT-docs-mechanics). |
| 3 | round12 register D5-s2-06 | `already-fixed` | tests/features_plan.py has 0 long units on 5316ce3584 (was 4). |
| 4 | round12 register D5-s2-07 | `already-fixed` | tests/features_model.py has 0 long units on 5316ce3584 (was 1). |
| 5 | round12 register D5-s2-08 | `already-fixed` | tests/features_inputs.py has 0 long units on 5316ce3584 (was 2). |
| 6 | round12 register D5-s2-10 | `already-fixed` | tests/features_surface.py has 0 long units on 5316ce3584 (was 1). |
| 7 | round12 register D5-s2-11 | `already-fixed` | dev/audit/harnesses/r10_rca_ci_critpath_3/replay.py has 0 long units on 5316ce3584 (was 2). |
| 8 | round12 register D5-s2-12 | `fixed` | dev/audit/harnesses/gate_lease_spawn_window.py:15-18 split --groups sentence (1 long unit -> 0). |
| 9 | round12 register D5-s3-03 | `already-fixed` | config_flow.py has no DEFAULT_*_TOPIC or coordinator._ecl110_topic references at 5316ce3584 (cured by 3f9e9cb71b). |
| 10 | round12 register D5-s3-05 | `fixed` | coordinator.py: 7 of 15 D5-k3-177 items already cured at 5316ce3584 (_restored_stores 7==7, position fallback, boost line, moments restart, duty floor, PINS); 8 remaining items fixed (cop_law.lift_curve, ForecastArrays seven -> thirteen, dangling What-if header removed above _init_ecl110, _forecast_arrays None default, _async_setup_peak_guard below, SolveRecord, fold_internal_gains clip, Two things matter here). |
| 11 | round12 register D5-s3-07 | `fixed` | dhw_planner.py:270 DhwPlan docstring 14 -> 13 keys (matches 13 dataclass fields). |
| 12 | round12 register D5-s3-10 | `already-fixed` | heat_price.py:14-15 already states hot water is priced with part-load derate via dhw_heat_cops. |
| 13 | round12 register D5-s3-04, comment half only: const.py comments beside FLOW_UNIT_TO_KG_S | `fixed` | const.py:221-242 beside FLOW_UNIT_TO_KG_S matches code (WATER_KG_PER_L=0.998, WATER_CP_KJ_PER_KG_K derivation, 8 units); POSITIVE_PARAM_FLOOR __init__.py ref already gone. Fixed 2 remaining D5-k3-2 comment items: moved R10-WATER-SETPOINT-FEEDBACK comment onto CONF_SPACE_SETPOINT_POWER_FEEDBACK and added boost.py and manual_plan.py to HEAT_PUMP_ACTION_STATES producer comment. |
| 14 | From the void finding D5-s4-19 (118d903a): DhwLegionella.async_load in store.py | `already-fixed` | Cured by 3f9e9cb71b in store_schema.py:508 (now LegionellaGuard.async_load; 0 DhwLegionella hits remain). |
| 15 | Plan revision 4 placement (85eb16f2): D5-s4-01, D5-s4-03, D5-s4-04, D5-s4-06, D5-s4-09, D5-s4-10, D5-s4-11, D5-s4-12, D5-s4-13, D5-s4-14, D5-s4-15, D5-s4-16, D5-s4-17, D5-s4-20 | `partially-fixed` | 7 already-fixed (D5-s4-01, 17 by 3f9e9cb71b; D5-s4-06, 09, 10, 11, 12 by #4957); 6 fixed on production Python (D5-s4-03: 2 hunks in off_restore.py; D5-s4-04: 18 hunks in optimizer.py; D5-s4-13: 1 hunk in store_schema.py, rest by 3f9e9cb71b; D5-s4-14: 20 hunks in sysid.py; D5-s4-15: 14 hunks in thermal_model.py, rest by 3f9e9cb71b; D5-s4-16: 5 hunks in topology.py, rest by 3f9e9cb71b; card nearest note at L807 left for card review); D5-s4-20 partially-fixed (#4957 cleared narrative/pump_signals/room_history/services; store_schema.py 2 -> 1 here; open: optimizer.py 66, thermal_model.py 45, mixing_valve.py 5, payload.py 5, off_restore.py 2, plus card units owned by R12-TEXT-card). |
| 16 | From the design of R12-OWNER-CARD-MODULES (708cb9a61a): one heading comment per subject cut in the card file | `deferred-owner-group` | heatpump-optimizer-card.js has 42 banner headings and omits headings for cuts including values, frame, drawing-shapes, gestures, windows, text, slot-model, setup-drawing, status-pill, score, advisor-table, navigation, process-table, card, and register (708cb9a61a:proto/seams/cuts_coarse.txt). R12-TEXT-comments-production edits not heatpump-optimizer-card.js, and R12-NZONE-CARD-DOCS is still at handoff (not merged). |

## D5-s4 sub-item breakdown (item 15)

| ID | Sub-disposition |
|---|---|
| `D5-s4-01` | already-fixed (3f9e9cb71b) |
| `D5-s4-03` | fixed (2 hunks, off_restore.py) |
| `D5-s4-04` | fixed (18 hunks, optimizer.py) |
| `D5-s4-06` | already-fixed (#4957) |
| `D5-s4-09` | already-fixed (#4957) |
| `D5-s4-10` | already-fixed (#4957) |
| `D5-s4-11` | already-fixed (#4957) |
| `D5-s4-12` | already-fixed (#4957) |
| `D5-s4-13` | fixed (store_schema.py _DHW_INTENSITY; rest 3f9e9cb71b) |
| `D5-s4-14` | fixed (20 hunks, sysid.py) |
| `D5-s4-15` | fixed (14 hunks, thermal_model.py; rest 3f9e9cb71b) |
| `D5-s4-16` | partially-fixed (5 hunks in topology.py; card nearest claim at L807 left for card review) |
| `D5-s4-17` | already-fixed (3f9e9cb71b) |
| `D5-s4-20` | partially-fixed (store_schema.py 2->1; 123 units remain in listed .py files plus card units in R12-TEXT-card) |

## Verification

- `ast_identical_stripped`: 10/10 files
- `comment_ratchet_text_only`: RESULT code_changed_files=0 line_shifted_hunks=10
- `comment_ratchet_base`: RESULT base=b94d5b453d8f files=262 long_units_base=1908 long_units_head=1907 (OK)
- `structure_py`: exit 0 after downward --record (class_excess_loc 15335->15332, max_class_loc 6558->6557, module_excess_loc 19640->19638)
- `doc_claims_subchecks`: check_ha_free_imports, check_service_count_comments, check_prefill_fault_hold, check_docs_strings_residue OK
