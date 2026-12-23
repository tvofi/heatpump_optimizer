Fix review: merge 5bcf50b61eacf662cb68c51e2ab51158c5d854ee

Round 2, delta only, #4878: the two findings of the last verdict, and the diff from the head it reviewed (42b23573f669e69b5f96e5c556a373d3c68bed81) to this one. That diff is a main merge (96384820e3), whose one hand resolution is dev/audit/config/class_ratchet.json, and six commits on tools/audit/classes/, dev/audit/ and tests/closures.json. No file under custom_components/, VERSION, the notes or a golden file changes. The live pull-request head is still 42b23573f6, so CI has not graded this head.

## The last verdict's findings

### 1. N-registry-leak: weak-keyed registries were counted, never checked. RESOLVED

| tree | finder's r10_registry_leak.py | this enumerator |
|---|---|---|
| round-10 baseline 17f1c55fad1b | not re-run (torn_alive=3 in the last verdict) | 2 seams: early_cutoff._STATES, store._NEWER_ON_DISK |
| this head | torn_alive=5 | 1 seam: arbiter_record.py:139 STATES |
| this head with `held.wiring = None` in release_supply (scratch copy) | torn_alive=0 | 0 seams |

- The class's recorded instance is now listed at its own baseline, and the enumerator moves with the finder's harness.
- The third row is the null for the other 32 weak registries on the path the harness drives. All 33 are module-level names; none is elsewhere.
- bugclasses.json records the one seam and names the production fix as not made.
Carry: dismissed: resolved at this head; the body routes the production leak to R12-SEAM-actuation-lifecycle

### 2. P7: operands were chosen by variable name. RESOLVED

- The last review's probe, adapted only to call the new scan(): lines 267, 268 and 278 are listed, float lines 263 and 275 are not. Line 267 still orders 2 of 40 evaluations wrongly, as before.
- coordinator.py:742, accuracy.py:601 and plan_step.py:85, the three found by reading, are listed.
- The 31 seams were read against the source: every one orders datetimes. Five order stamps that are UTC in fact (dhw_schedule.py:631, open_meteo.py:165, 220 and 478, replay_doc.py:165). The body and the register say a seam is an ordering not shown to be true, so this is over-listing, not a wrong count.
- None of the 23 UNTYPED lines was found to order datetimes; dhw_start.py:95 could not be settled by reading.
- r12_order_trace.py reproduces: sites_executed=1152 datetime_sites=45 missed=1 false_numeric=0 datetime_untyped=0 seams_executed=17, and its --perturb raises missed by 1. The one miss is inputs.py:353, which the body discloses.
Carry: dismissed: resolved at this head

## The delta

- tests/class_ratchet.py: classes=21 controls_run=18 void=1 failed=0. All 18 null controls read 0; the 17 P7 and 18 N-registry-leak perturbations each move their count by one.
- The three mutants the body names are killed.
- P1 39 -> 80: ruled on in its own section below.
- Reviewer's plants, P7: 12 of 12 local orderings in shapes the rule reads move seams by one, and 3 of 3 clean ones move nothing.
- structure.py, closure.py selftest, harness_headers.py and fold_ledger.py check pass. The head merges cleanly with main.

## The P1 record, 39 -> 80 (ruling asked for by the orchestrator)

**Ruling: the rise lets no new seam in, so 80 is sound as a ceiling. It is not a count of 80 defects: 9 of the 22 new seams sampled are false hits.** The approval itself is not this review's to give.

1. **Same tree: yes.** On this head main's enumerator flags 39 and this one flags those 39 plus 41, losing none. On main's own tree both read the same as here, so all 41 are in main's code. The 41: overflow-float 24, overflow-ts 6, attr-plausibility 6, bool-int 3, json-envelope 2.

2. **Sample, 22 of 41,** by running the function (18) or reading it (4, marked r). The sample was picked to cover every shape, so its rate is not an estimate for all 41.

| reading | seams |
|---|---|
| real, 6 | assistant_flow ai_task_entity_ids (attribute 'abc' raises ValueError); inputs setpoint_step, _own_range and setpoint_and_unit (1e12 passes through); freq_control resolve_reading (r: min and max taken unbounded); fault_log _iso (a stored since_s of 1e12 loads, then raises "year must be in 1..9999") |
| guard missing, reach not shown, 5 | flow_lift CouplingShare.restore, grid_fee peak_window_shown, quiet_windows silent_cap_kw, boost _due_inside_horizon, scenario_offer _finite_field: each raises OverflowError on a Python int above 1e308. orjson refuses such a number, so a boundary that parses with it cannot deliver one |
| false hit, 9 | cop_law _row_values, debugger trace_cell, fault_log flag_text, grid_fee _parse_rule, replay_doc text_ok and inputs InputReader.read (r) convert text, and float() of text gives inf, never OverflowError; duty_switch _tally refuses a bool through _stored_number; coordinator _parse_ecl110_state (r) has its caller catch the error; services module level (r) reads the package's own en.json |
| not settled, 2 | draw_range _cell and notifier _manual accept a bool, but both read values the package writes itself |

3. **Carrier.** Issue #3757 (P1) is open, and R12-CLASS-CLOSE-PRODUCT on handoff/audit-r12-roster lists it. That group is the live route for the 41. Whether its brief names them was not checked; tests/class_ratchet.py prints each by name.

Note: over-listing-unstated: overflow-float flags float() of text, where OverflowError cannot occur, and the bugclasses.json residual calls all 80 "what the barrier freezes and does not yet close". False hits err on the refusing side: a later harmless `float(text)` under `except ValueError` would turn the gate red. Skipping operands that pkg_types.py types as text would remove some of these and lower the record; others have no inferred type today.
Carry: #3757

## Notes, none blocking: no seam in the tree is hidden by any of them

Note: residue-unstated: pkg_types.py does not resolve an annotation written `module.Class`. 78 annotations in the package that name a package class this way read as unknown, among them ArbiterState's own fields (arbiter_record.py:121, 129, 130) and number_restore._NUMBER_OWNERS. The docstrings describe the gap as a type the package does not state, but here it does. Resolving them in a scratch copy changes nothing today: P7's output is identical, and N-registry-leak reads 1 here and 0 with the wiring dropped. A later seam behind such an annotation can pass the gate. The fix is four lines in `_anno`.
Carry: #2231

Note: residue-unstated: N-registry-leak does not read a pin stored by `held.field += [..]`, `held.field[k] = ..`, `registry.update({..})`, `setattr(held, ..)` or a lambda's default argument. Each was planted and the count stayed at 0. The package's uses of the first four with a value not known to be plain (22) were read, and none stores a coordinator on a registry's value. The fifth was planted only.
Carry: #2231

Note: doc-inexact: p7_dst_compare.py says an ordering with no inferred type prints as UNTYPED. Only comparisons print; 50 calls (min, max, sorted, sort) are skipped silently. The ones that were not plainly numbers or text were read and none orders datetimes. An ordering keyed by itemgetter or attrgetter falls in this gap.
Carry: #3786

Note: carry-unverified: the body sends the wiring leak and next_gchv_window's misfire to round-12 groups through `Carry: dismissed`. Whether those groups' briefs hold them was not checked. Issues #2231 and #3786 are closed, so the briefs are the only live route.
Carry: dismissed: orchestrator confirms the two groups' briefs

## Not verified

- The body's mutant wave (1116 drawn, 299 alive) was not re-run.
- env_drift.py --all did not finish in 100 s here. The delta changes no production or golden file.
- tests/entities.py did not run to its end here (it also timed out at 400 s on main); it is left to CI. In the part that ran, the failures not also printed on main were two tries of the hb:positive_control timing check, whose stack sampler did not name a 600 ms spin on this loaded host; the delta does not reach that check.

pending-ci: gate. The combined test and CI at this head remain.

RESULT registry_leak torn_alive=5 enumerator_seams=1 with_wiring_dropped=0/0
RESULT p7 seams=31 checked=71 untyped=23 hidden_by_unread_annotations=0
RESULT p1_main_enumerator=39 p1_branch_enumerator=80 lost=0
RESULT p1_new=41 sampled=22 real=6 reach_not_shown=5 false_hit=9 not_settled=2
