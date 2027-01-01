# verify-D5-4, audit round 13

59 findings: verify 56, weaken 3, refute 0, unresolved 0.

Counts and delivered values only, so contention does not touch them; load1 was 1.5 to 6.6 over the runs, thread_factor 1.00 to 1.08.

Harnesses: `v_zone_save.py` (01), `v_combi.py` (02), `v_headers.py` (03), `v_units.py` with `v_table.py` (04 to 59, and the units inside 03).
Evidence quotes for the units were gathered by read-only helpers; every check, run and vote is the verifier's.

## D5-s4-01: verify, medium

- metric: zone-group installs (layouts x group counts) whose own card Tidy + Save payload SERVICE_SCHEMA_APPLY_TOPOLOGY refuses
- finder's number re-run: 1; mine: 6 of 6 refused; null 0 of 3; zone places admitted: 0 of 6
- method: finder's probes.py with its perturbation; own v_zone_save.py: the real card's drawing, LayoutEditor.tidy and save in Node, its payload through the real schema
- attacks: What goes wrong: a household with zone groups cannot save a layout after moving a zone box or pressing Tidy, the layout change is lost with the positions, an error is shown, and Undo plus a save without moving a zone box is the way round. Heating is unaffected, so not high. Reach attacked: not only a drag, Tidy alone sends every box, 6 of 6 refused. Null control 0 of 3 houses without groups. Perturbation to 0 in both harnesses. Same fault as D5-s4-43 unit 7357f83a96.
- reach: yes: the admin's layout editor in the real card, and the service schema Home Assistant applies; no stub in the path measured
- class N-vocabulary-drift; seam rule enumerates: no: it finds the set and the schema, not the card's box and save side, where the refused keys are made

## D5-s4-02: weaken, low

- metric: lowest tap temperature, less the tap minimum, that a written combi target delivers where the need exceeds the user's limit, over 534 set-point, minimum and effectiveness cells per entity step
- finder's number re-run: 55.0; mine: 334 of 534 cells under the need at step 5, 287 at step 1, 260 at step 0.5; lowest tap margin 0.0, 3.2 and 3.6 K
- method: finder's probes.py with its perturbation; own v_combi.py sweep of dhw_step_target_c over steps 0.5, 1 and 5 C
- attacks: What goes wrong in the house: the store is asked for less than the need by up to 4.44 K (0.89 K on a 1 C step), but the need carries a 4 K tap margin and the written target still gives the tap its minimum in every one of 1602 cells (lowest margin 0.0 K at step 5, 3.2 K at step 1). The docstring is false and no cold tap follows from the rounding, hence low. Perturbation (round up): 0 cells below the need. Null control, a tank that is no combi: no raised need, and steps 0.5 and 1 write no shortfall. Same fault as D5-s4-42 unit a1e4c5cc85.
- reach: yes: pump_arbiter, setpoint_check and dhw_start call it with the entity's grid on a combi install
- class I5; seam rule enumerates: yes: it lists every caller and every bounded() rounding

## D5-s4-03: verify, low

- metric: accused header commands that exit non-zero with a traceback and print no RESULT line, each in a fresh one-commit copy of the tree
- finder's number re-run: 6; mine: 6 crash, 1 of them already a record by the README's rule; null 0 of 2
- method: finder's run_headers.py, base and perturbed; own v_headers.py
- attacks: Who meets it: a developer or judge who re-runs the harness; no household does. Null control 0 of 2. Perturbation: the eg_b11 stub repaired runs, 6 -> 5. Attack that lands in part: moved_paths.py already flags dual_path.py [STALE?], and dev/audit/README.md makes such a harness a record that is not re-run, so 5 commands of 4 harnesses are live faults. Overlaps D5-s4-51 (dual_path).
- reach: developer only: the harness headers; production code is not at fault
- class I5; seam rule enumerates: yes for this directory: it lists every tracked harness there; it does not run them

## D5-s4-04: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 33 units listed, all 1 of the 1 disputed ones among them

## D5-s4-05: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 18 units listed, all 1 of the 1 disputed ones among them

## D5-s4-06: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 8 units listed, all 1 of the 1 disputed ones among them

## D5-s4-07: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 2; mine: 2
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (2 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 2 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 20 units listed, all 2 of the 2 disputed ones among them

## D5-s4-08: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 7; mine: 7
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (7 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 7 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 78 units listed, all 7 of the 7 disputed ones among them

## D5-s4-09: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 8 units listed, all 1 of the 1 disputed ones among them

## D5-s4-10: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 10 units listed, all 1 of the 1 disputed ones among them

## D5-s4-11: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 2; mine: 2
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (2 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 2 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 10 units listed, all 2 of the 2 disputed ones among them

## D5-s4-12: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. The corpus tool prints tabled 8 (rotenso_windmi) and 2 (fisher_water_heatpump); the comment says six and two. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 5 units listed, all 1 of the 1 disputed ones among them

## D5-s4-13: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 3; mine: 3
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (3 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 3 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 35 units listed, all 3 of the 3 disputed ones among them

## D5-s4-14: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Partly right words: '2026-1-5' does sort last in Jan-Sep 2026, and does not from October 2026 on. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 72 units listed, all 1 of the 1 disputed ones among them

## D5-s4-15: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 34 units listed, all 1 of the 1 disputed ones among them

## D5-s4-16: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 8 units listed, all 1 of the 1 disputed ones among them

## D5-s4-17: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 23 units listed, all 1 of the 1 disputed ones among them

## D5-s4-18: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 13; mine: 13
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (13 checks, 3 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 13 was read against the code it describes and given its own check, 3 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 203 units listed, all 13 of the 13 disputed ones among them

## D5-s4-19: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 4; mine: 4
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (4 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 4 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 33 units listed, all 4 of the 4 disputed ones among them

## D5-s4-20: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 27 units listed, all 1 of the 1 disputed ones among them

## D5-s4-21: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 4; mine: 4
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (4 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 4 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 51 units listed, all 4 of the 4 disputed ones among them

## D5-s4-22: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 19 units listed, all 1 of the 1 disputed ones among them

## D5-s4-23: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 3; mine: 3
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (3 checks, 2 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 3 was read against the code it describes and given its own check, 2 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 39 units listed, all 3 of the 3 disputed ones among them

## D5-s4-24: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 11; mine: 11
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (11 checks, 2 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 11 was read against the code it describes and given its own check, 2 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 242 units listed, all 11 of the 11 disputed ones among them

## D5-s4-25: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 2; mine: 2
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (2 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 2 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 105 units listed, all 2 of the 2 disputed ones among them

## D5-s4-26: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 3; mine: 3
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (3 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 3 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 14 units listed, all 3 of the 3 disputed ones among them

## D5-s4-27: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 33 units listed, all 1 of the 1 disputed ones among them

## D5-s4-28: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 42 units listed, all 1 of the 1 disputed ones among them

## D5-s4-29: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 31 units listed, all 1 of the 1 disputed ones among them

## D5-s4-30: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 14 units listed, all 1 of the 1 disputed ones among them

## D5-s4-31: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 3; mine: 3
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (3 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 3 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 17 units listed, all 3 of the 3 disputed ones among them

## D5-s4-32: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 10 units listed, all 1 of the 1 disputed ones among them

## D5-s4-33: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 3; mine: 3
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (3 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 3 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 30 units listed, all 3 of the 3 disputed ones among them

## D5-s4-34: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 21 units listed, all 1 of the 1 disputed ones among them

## D5-s4-35: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 4; mine: 4
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (4 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 4 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Overlap: its units 9948c42521 and 85ac80c8c3 state the same faults as D5-s4-56's strings. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 98 units listed, all 4 of the 4 disputed ones among them

## D5-s4-36: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 19 units listed, all 1 of the 1 disputed ones among them

## D5-s4-37: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 23 units listed, all 1 of the 1 disputed ones among them

## D5-s4-38: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 12; mine: 12
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (12 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 12 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 200 units listed, all 12 of the 12 disputed ones among them

## D5-s4-39: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 21 units listed, all 1 of the 1 disputed ones among them

## D5-s4-40: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 6; mine: 6
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (6 checks, 4 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 6 was read against the code it describes and given its own check, 4 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Peaks 9/5/4 kW: the threshold is 4 kW, so the 8 kW hour the comments call free is charged; the published figure itself is right. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 92 units listed, all 6 of the 6 disputed ones among them

## D5-s4-41: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 11; mine: 11
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (11 checks, 2 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 11 was read against the code it describes and given its own check, 2 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Overlap: its unit f50a9f91a3 is the COP-sensor fact of D5-s4-58's three COP strings. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 137 units listed, all 11 of the 11 disputed ones among them

## D5-s4-42: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 11; mine: 11
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (11 checks, 4 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 11 was read against the code it describes and given its own check, 4 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Overlap: its unit a1e4c5cc85 is D5-s4-02's fault. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 325 units listed, all 11 of the 11 disputed ones among them

## D5-s4-43: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 8; mine: 8
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (8 checks, 3 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 8 was read against the code it describes and given its own check, 3 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Wood heat without a valve: buffer 34.76 C with and without 3 kW, room 20.80 -> 20.82 C, so it is not folded into the tank. Overlap: its unit 7357f83a96 is D5-s4-01's fault. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 72 units listed, all 8 of the 8 disputed ones among them

## D5-s4-44: weaken, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 4; mine: 3
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (4 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 4 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Overturned: d4ea6792d1: 'zero or less is off' is enforced by SecondSource.at, the only producer; a zero-capacity SourceStep is never built, so the sentence holds in the house. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 83 units listed, all 4 of the 4 disputed ones among them

## D5-s4-45: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 52; mine: 52
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (52 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 52 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. 52 units are 51 faults: bdb31f0c06 and cfa462f89b state one window fallback twice. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: the comment is read by maintainers only; the code it describes is production code that real Home Assistant runs
- class I5; seam rule enumerates: yes: exit 0, 1250 units listed, all 52 of the 52 disputed ones among them

## D5-s4-46: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 4 units listed, all 1 of the 1 disputed ones among them

## D5-s4-47: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Run: the assumed select with no duty sensor closes 'unmeasured', the header says 'unknown'. Overlap: the same renamed verdict word as D5-s4-48. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 2 units listed, all 1 of the 1 disputed ones among them

## D5-s4-48: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Run with --assumed: the one-end arm closes 'unmeasured', the header says 'unknown'. Overlap: the same renamed verdict word as D5-s4-47. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 3 units listed, all 1 of the 1 disputed ones among them

## D5-s4-49: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 1 units listed, all 1 of the 1 disputed ones among them

## D5-s4-50: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 2; mine: 2
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (2 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 2 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 6 units listed, all 2 of the 2 disputed ones among them

## D5-s4-51: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 4; mine: 4
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (4 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 4 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Overlap: its units ae3bd28160 and 2ad21dd16c are D5-s4-03's dual_path crash. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 16 units listed, all 4 of the 4 disputed ones among them

## D5-s4-52: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 2; mine: 2
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (2 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 2 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 5 units listed, all 2 of the 2 disputed ones among them

## D5-s4-53: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 2 units listed, all 1 of the 1 disputed ones among them

## D5-s4-54: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. The finder's 'only r12_emitter_rows.py imports it' is wrong: tests/features_model.py loads it too; no production module does, which is what the sentence needs. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 39 units listed, all 1 of the 1 disputed ones among them

## D5-s4-55: verify, low

- metric: comment units of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 2; mine: 2
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (2 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 2 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a maintainer is misled; the house does nothing wrong.
- reach: developer only: a harness or test file that never runs in Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 110 units listed, all 2 of the 2 disputed ones among them

## D5-s4-56: verify, low

- metric: strings of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 3; mine: 3
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (3 checks, 1 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 3 was read against the code it describes and given its own check, 1 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Overlap: the same faults as two comment units of D5-s4-35. Consequence: a reader of the text is told something untrue; nothing in the house is controlled by it.
- reach: no: the strings are Domain.whole documentation, read by no production or test code found, so the finder's user-visible does not hold; maintainers read them
- class I5; seam rule enumerates: yes: exit 0, 69 units listed, all 3 of the 3 disputed ones among them

## D5-s4-57: verify, low

- metric: strings of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 11; mine: 11
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (11 checks, 11 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 11 was read against the code it describes and given its own check, 11 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. The 11 units are one English sentence, its 5 repeats as a translation key and 5 translations: one fault. Driven: single zone, 50 C, 1 h, no power -> 49.52 C. Consequence: a reader of the text is told something untrue; nothing in the house is controlled by it.
- reach: yes: shown in the card's interface in real Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 794 units listed, all 11 of the 11 disputed ones among them

## D5-s4-58: weaken, low

- metric: strings of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 13; mine: 12
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (13 checks, 3 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 13 was read against the code it describes and given its own check, 3 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Overturned: d728591566: 'a refit needs {need} settled days' is a true necessary condition; the unmentioned pairs gate makes it incomplete, not false. The lower edge is the plan less sigma and is floored nowhere (45.5 C at sigma 2 -> 43.5 C under a 45 C minimum), so the three translated notes are false for a stronger reason than the finder's, and the English original is false too (a lead). Consequence: a reader of the text is told something untrue; nothing in the house is controlled by it.
- reach: yes: shown in the card's interface in real Home Assistant
- class I5; seam rule enumerates: yes: exit 0, 4142 units listed, all 13 of the 13 disputed ones among them

## D5-s4-59: verify, low

- metric: strings of the file whose disputed words stand in the tree and are contradicted by my own check of the code (driven where the claim is behavioural)
- finder's number re-run: 1; mine: 1
- method: finder's c1.py, base and both perturbations; own v_units.py with v_table.py (1 checks, 0 driven)
- attacks: The finder's count is a text match of its own anchors, so it proves the anchors exist and not the contradiction; each of the 1 was read against the code it describes and given its own check, 0 by driving production code. Perturbations both to 0; null control (the disputed words blanked) 0. Leave-one-out: the count drops by one per unit, no aggregate hides a cell. Consequence: a reader of the text is told something untrue; nothing in the house is controlled by it.
- reach: developer only: a test's printed name
- class I5; seam rule enumerates: yes: exit 0, 290 units listed, all 1 of the 1 disputed ones among them

## Ledger sample (seed 13, 30 rows of verdict `true` from each ledger of seat D5-s4)

Drawn by random.Random(13).sample over the `true` rows in file order; each sentence read against its code.

| ledger | rows `true` | false or unsupported of 30 | miss rate |
|---|---|---|---|
| ledger_m3.tsv | 2863 | 1 | 3.3 % |
| ledger_m4.tsv | 4015 | 1 | 3.3 % |
| seat D5-s4, both | 6878 | 2 of 60 | 3.3 % |

| row | unit | verdict |
|---|---|---|
| m3.1 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#dfdbc7deb7` L1593 | true |
| m3.2 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#78a98dedb3` L1989 | true |
| m3.3 | `tests/features_dhw.py#4ae5862f1a` L2231 | true |
| m3.4 | `tests/features_dhw.py#13d9e834a7` L2161 | true |
| m3.5 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#35a2924b73` L667 | true |
| m3.6 | `dev/audit/harnesses/features_freeze.py#3a192aeba6` L653 | true |
| m3.7 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#2cf088174b` L1205 | true |
| m3.8 | `tests/features_dhw.py#fc4f4838da` L725 | true |
| m3.9 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#6a9bdceab4` L300 | true |
| m3.10 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#59a679bc36` L1131 | true |
| m3.11 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#e8dfe9945b` L6133 | true |
| m3.12 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#57d0a98704` L685 | true |
| m3.13 | `custom_components/heatpump_optimizer/topology.py#113a62e687.4` L628 | true |
| m3.14 | `custom_components/heatpump_optimizer/store_schema.py#3c36cf81c6` L279 | true |
| m3.15 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#1a61f1ed61` L4948 | true |
| m3.16 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#4057de5ad4` L1051 | true |
| m3.17 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#5233afb91f` L2035 | true |
| m3.18 | `custom_components/heatpump_optimizer/narrative.py#fcb34bfe18` L177 | true |
| m3.19 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#f661ba3c28` L3709 | true |
| m3.20 | `custom_components/heatpump_optimizer/topology.py#f09d2a9959` L527 | true |
| m3.21 | `tests/features_dhw.py#16bebe0a9d` L2179 | true |
| m3.22 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#fc663e94cd` L5802 | true |
| m3.23 | `custom_components/heatpump_optimizer/narrative.py#c1edd0ba29` L103 | true |
| m3.24 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#a3b6377935` L1818 | true |
| m3.25 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#18d194b049` L297 | true |
| m3.26 | `custom_components/heatpump_optimizer/sysid.py#33eda40b7e` L1387 | true |
| m3.27 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#10a590cd59` L1636 | true |
| m3.28 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#2d53060d08` L3998 | true |
| m3.29 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#da1ff42152` L3809 | true |
| m3.30 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#9ba0a8d52f` L104 | FALSE: the legend says 'arrows & dashes move with flow'; processChevron draws static arrowheads (.pv-chevron has no animation), only .pv-dots moves |
| m4.1 | `custom_components/heatpump_optimizer/sensor.py#7c689798e6` L1951 | true |
| m4.2 | `custom_components/heatpump_optimizer/services.py#65e326c72e` L1005 | true |
| m4.3 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#e4cbcc145c` L8742 | true |
| m4.4 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#c61ca981ac` L23932 | true |
| m4.5 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#7e1f4c9b0f` L8673 | true |
| m4.6 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#062afe81d6` L17556 | true |
| m4.7 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#891ca4956f` L20713 | true |
| m4.8 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#f38a304852` L22888 | true |
| m4.9 | `custom_components/heatpump_optimizer/pv.py#916e1d982e` L169 | true |
| m4.10 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#ddf71a9e9f` L6970 | true |
| m4.11 | `custom_components/heatpump_optimizer/sensor.py#d14b1718e6` L2488 | true |
| m4.12 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#e98f6c8bc2` L7713 | true |
| m4.13 | `custom_components/heatpump_optimizer/pump_arbiter.py#69ded708b5` L374 | true |
| m4.14 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#a5f042a833` L21831 | true |
| m4.15 | `custom_components/heatpump_optimizer/sensor.py#640dcce841` L1715 | true |
| m4.16 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#6f12f30e34` L6333 | true |
| m4.17 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#a854dcc4a8` L13077 | true |
| m4.18 | `custom_components/heatpump_optimizer/pv.py#61b3872450` L49 | true |
| m4.19 | `custom_components/heatpump_optimizer/pump_arbiter.py#86b759465b` L1520 | FALSE: 'Every mode write lands in _write'; supply_hold.return_heating writes the mode through pump_mode.write_mode and never through _write |
| m4.20 | `custom_components/heatpump_optimizer/price_model.py#bdd117c426` L1 | true |
| m4.21 | `custom_components/heatpump_optimizer/thermal_model.py#4ba64784e1` L2194 | true |
| m4.22 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#fab92740d0` L20521 | true |
| m4.23 | `custom_components/heatpump_optimizer/scenario_savings.py#2246c2ab99` L368 | true |
| m4.24 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#6b44aa00cf` L13779 | true |
| m4.25 | `custom_components/heatpump_optimizer/services.py#96f2f8541f` L1454 | true |
| m4.26 | `custom_components/heatpump_optimizer/notifier.py#a5859f683e` L284 | true |
| m4.27 | `custom_components/heatpump_optimizer/sysid.py#7db4289218` L1595 | true |
| m4.28 | `custom_components/heatpump_optimizer/pump_arbiter.py#4f5b72b7a8` L1280 | true |
| m4.29 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#22aa8e7a3e` L20024 | true |
| m4.30 | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js#a2d6649887` L8685 | true |

## Leads (not findings)

- card legend `9ba0a8d52f` L104: 'arrows & dashes move with flow'; the arrows are static.
- pump_arbiter.py `86b759465b` L1520: 'Every mode write lands in _write'; supply_hold.return_heating's does not.
- card `series.dhw_band_note_floored`, English and the other languages: 'floored at the window minimum'; the band is the plan less sigma with no floor in published_plan.py or the card (45.5 C at sigma 2 reads 43.5 C).
- topology.py POSITION_PLACES comment: 'which tests/features.py refuses'; its two box checks do not see a zone-group box, which is why D5-s4-01 passes the suite.
- zone-group houses: the card's Tidy alone makes the next Save refused (see D5-s4-01).
