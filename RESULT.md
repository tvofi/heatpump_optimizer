INCOMPLETE
R13-NUMBER-DOOR, read from the home's side at ef42788c23 (merge base 4989674191). Later commits of the branch are unread.

## Findings, by weight
No blocking finding is proven.

1. Low, proven by a run: the class record does not keep what the branch gained.
   - Who meets it: nobody at home; the next change to the package does.
   - The line: `dev/audit/config/class_ratchet.json`, class P1 (#3757): `seams_flagged` is recorded at 70 and the branch leaves it there.
   - What happens: the class's enumerator, each tree with its own copy, flags 66 places at the merge base and 35 at the head. `tests/class_ratchet.py` passes any count below the record, so 35 new flagged places would pass before one is refused. Before the branch that room was 4.
   - What should: 35 recorded in this pull request, as the ratchet's own text asks. `bugclasses.json:221` still says 80 places for the class.
   - Not compared: whether the branch also changed the enumerator itself.
2. Low, by reading only, not run: a sibling place that is not behind the door.
   - Who meets it: someone who calls `apply_topology` by hand with `nan` or `inf` in `positions`.
   - The line: services.py:260-264 takes the pair with `vol.Coerce(float)`, and about services.py:1126-1130 stores it in the entry's options as `[float(x), float(y)]`. No finite test was seen between them.
   - Not followed: what it does after a restart, and whether main has it too.
3. A suspicion, not settled: a price entity whose rows carry `Decimal` values.
   - `finite_float` takes text or a `Real`, and a `Decimal` is not a `Real`, so `price_model._raw_value` would drop such a row.
   - Not established: whether the old code read it, and whether any price entity publishes such values. The probe was cut off before it answered.

## The nine findings of the group: each closed in the code at the head (read), and the test that holds it
- D1-s3-76 `emitter_learning._parse_matrices`, each cell read by itself: guard_pins.py:20000.
- D1-s3-77 hand-written guards now use `finite_float`: the census in tests/finite_boundary.py and rows with 10**400. No test names the id.
- D1-s3-86 `plan_promise` and `internal_gains_at`: the rows "plan promise" and "internal gains".
- D1-s3-87 `_stored_learner` reads both values before either acts: guard_pins.py:19988. `StandbyCooling.load` has the same repair and its own row.
- D10-s3-01 entry fields typed in away, boost, pump_arbiter and early_cutoff: tests/doc_claims.py now reads class fields.
- D2-s2-73 `delivered_ratio` and `defrost.observe`: guard_pins.py:20011 and the defrost rows.
- D7-s3-77 `_due_inside_horizon` and `pump_slots.observed`: the boost row and the `night` helper row.
- D7-s3-78 `_stored_peaks`, `_over_age`, `_comfort`: guard_pins.py:20015.
- D7-s3-80 `store._poisoned`: guard_pins.py:20024.
- That such rows fail on the old code is the first reviewer's run; it was not repeated here. The roster's `carry` list for the group is empty.

## Followed and found right
- Run: every declared stored field of v12.0.0, the merge base and the head against one table of odd values: 570 / 572 / 572 fields, no difference between merge base and head, none of v12.0.0 missing. The count fields looked at are declared whole numbers in all three, so the update brings no fractional count there.
- Read: the attribute readers the enumerator still flags (`_own_range`, `number_reading`, `setpoint_and_unit`, `setpoint_step`, `resolve_reading`) go through `finite_float` or `temperature_c`, and a missing minimum, maximum or step has a fallback. They are flagged for having no plausibility window.
- Read: a sensor state that is nan or inf, or overflows in the unit conversion, raises at inputs.py:1032 and is refused like a word.
- Read: a NaN target on the thermostat is refused before anything is written. Boost lengths of nan, inf and 1e300 are handled.
- Read: without hot water the day's promise gets the plan's empty list (optimizer.py:2530, coordinator.py:7194), which `plan_promise` accepts. `None` would raise there; no writer of `None` was seen, but `_float_list` was not opened.
- Read: the breach figures are written as rounded floats, so accepting a whole number changes nothing.
- Read: a snapshot rollback goes through JSON text, so only lists reach `finite_floats`. The fault log is admitted before it is loaded. Every caller of `normalize_profile` passes a list.
- Read: three differences that no writer of the integration was seen to trigger: a negative comfort override count restarts the estimator; a curve bias or drift sum at infinity reads 0 instead of the clamp; a stored `true` for a whole number gives the default.

Left: part 2, the walk of eight homes, is not done, none was run or followed hour by hour; commits after ef42788c23; whether the `entry` handed to `early_cutoff.arm` is the object `inp.entry` was (the off-restore is keyed on it); the container type `duty_legs.priced_pair` gets at optimizer.py:323, 330, 346; the stored counts of the price model's days, `freq_map`, `cop_baseline` and `capacity_envelope`; the `refit` restore; the stored seconds given to `fromtimestamp` in `sysid._probe_waits` and `fault_log._iso`; outside numbers read without the door at zone_flow.py:187-188, coordinator.py:2328, 2412-2414, 6535-6539, issued_forecasts.py:255, scenario_offer.py:527, 565, topology.py:1440, 1718, price_model.py:792, draw_range.py:416; the probe for item 3.
