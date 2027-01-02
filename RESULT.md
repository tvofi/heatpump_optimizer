INCOMPLETE
R13-NUMBER-DOOR, read from the home's side at ef42788c23 (merge base 4989674191), then the production delta up to 510264fe14 (heat_curve.py, off_restore.py, zone_learning.py).

## Findings, by weight
No blocking finding is proven.

1. Low, proven by a run: the class record does not keep what the branch gained.
   - Who meets it: nobody at home; the next change to the package does.
   - The line: `dev/audit/config/class_ratchet.json`, class P1 (#3757): `seams_flagged` is recorded at 70, and no commit up to 510264fe14 touches the file's P1 count.
   - What happens: the class's enumerator, the same file in both trees, flags 66 places at the merge base and 35 at ef42788c23. `tests/class_ratchet.py` passes any count below the record, so 35 new flagged places would pass before one is refused. Before the branch that room was 4.
   - What should: the count measured at the frozen head (35 at ef42788c23) recorded in this pull request, as the ratchet's own text asks. `bugclasses.json:221` still says 80 places for the class.
2. Low, by reading only, not run: a sibling place that is not behind the door, the same at the merge base.
   - Who meets it: someone who calls `apply_topology` by hand with `nan` or `inf` in `positions`.
   - The line: services.py:260-264 takes the pair with `vol.Coerce(float)`, and about services.py:1121-1130 stores it in the entry's options as `[float(x), float(y)]`. No finite test was seen between them.
   - What it reaches: the drawing of the plant diagram (const.py:451, topology.py:1118-1134). What the card draws then was not followed.

## The nine findings of the group: each closed in the code at ef42788c23 (read), and the test that holds it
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
- Run: every declared stored field of v12.0.0, the merge base and ef42788c23 against one table of odd values: 570 / 572 / 572 fields, no difference between merge base and head, none of v12.0.0 missing. The count fields looked at are declared whole numbers in all three, so the update brings no fractional count there.
- Run: a price entity whose rows are Decimal, float32, int64, text, float or bool gives the same at the merge base and ef42788c23; both refuse Decimal and bool, and v12.0.0 has the same reader.
- Read, the delta to 510264fe14: the heat curve is the only consumer that keeps a stored state in off_restore.py, so reading `written`, `previous`, `count` and `misses` as figures at load costs no other consumer its text; a `count` or `misses` of none is taken as 0 or false where heat_curve.py uses it.
- Read: the attribute readers the enumerator still flags (`_own_range`, `number_reading`, `setpoint_and_unit`, `setpoint_step`, `resolve_reading`) go through `finite_float` or `temperature_c`, and a missing minimum, maximum or step has a fallback. They are flagged for having no plausibility window.
- Read: a sensor state that is nan or inf, or overflows in the unit conversion, raises at inputs.py:1032 and is refused like a word.
- Read: a NaN target on the thermostat is refused before anything is written. Boost lengths of nan, inf and 1e300 are handled.
- Read: without hot water the day's promise gets an empty list (`_float_list`, optimizer.py:884; coordinator.py:7194), which `plan_promise` accepts.
- Read: the `entry` now handed to `early_cutoff.arm` (coordinator.py:5248) is the same object `inp.entry` was (coordinator.py:3230), and the off-restore is keyed on it.
- Read: `duty_legs.priced_pair` gets tuples, from `planner_pairs` (duty_switch.py:436) or the defaults (optimizer.py:2701). The breach figures are written as rounded floats, so accepting a whole number changes nothing.
- Read: a snapshot rollback goes through JSON text, so only lists reach `finite_floats`. The fault log is admitted before it is loaded. Every caller of `normalize_profile` passes a list.
- Read: three differences that no writer of the integration was seen to trigger: a negative comfort override count restarts the estimator; a curve bias or drift sum at infinity reads 0 instead of the clamp; a stored `true` for a whole number gives the default.

Left: part 2, the walk of eight homes, is not done here, none was run or followed hour by hour; commits after 510264fe14, and the count of item 1 there; the stored counts of the price model's days, `freq_map`, `cop_baseline` and `capacity_envelope`; the `refit` restore; the stored seconds given to `fromtimestamp` in `sysid._probe_waits` and `fault_log._iso`; outside numbers read without the door at zone_flow.py:187-188, coordinator.py:2328, 2412-2414, 6535-6539, issued_forecasts.py:255, scenario_offer.py:527, 565, topology.py:1440, 1718, price_model.py:792, draw_range.py:416.
