A repair notice now lives as long as its cause, and belongs to the installation that raised it. Before, a reload took notices down while the fault was still there, a deleted installation left six behind, two installations overwrote each other's, and a house without hot water was offered a write to its tank.

Group R13-SEAM-NOTICES, decision ADR-R13-011. All ten findings are here. The roll-up #4746 stays open: its four members are closed, and what is left of its class is D1-s3-02 (#5180), which another group holds.

Closes #5093

Closes #5097

Closes #5112

Closes #5200

Closes #5231

Closes #5232

Closes #5233

Closes #5310

Closes #5321

Closes #5460

## What changes for a house

- **Hot water off (#5097, #5093).** No write to the set-point entity is offered, no disinfection runs or is counted down, and no window or hold is stated. #5097 is the first commit, alone.
- **A reload (#5233).** Nothing is taken down at the unload. The first whole cycle after it clears what was not raised again, so a notice the user ignored stays ignored. An entry that is switched off clears what no later cycle will judge.
- **Two installations (#5200).** Each has its own notice, and one's Fix takes down its own.
- **Removal (#5231).** Every notice of the entry goes with it, also one restored from before a restart.
- **A feature switched off (#5232).** The two disinfection notices and the efficiency notice go when nothing can clear them any more.
- **The clock set back (#5310).** The age of the plan, of the weather and of the last disinfection is unknown, not 0. Six more limits on elapsed time no longer last the step longer: the peak guard's spacing of meter events, the what-if's, the weekly snapshot, the silent floor sensor, a write waiting for its echo, and a cooling mode sent back.
- **The manual plan (#5112).** An update without plan data, or a time in Off, no longer sends the same message twice. An override taken back and set again to the same end is told again, as on main.
- **Electric rescues in summer (#5321).** Each is saved when it is recorded.
- **A store that is not read** keeps the notices its latches answer for (frequency stand-down, efficiency, accuracy drift).
- **A fault hold** lasts as long as its alarm, whatever the clock does. A retried write, a hot-water-only stretch, the frequency rewrite, a lost disinfection switch and a cycle's twelve-hour bound are counted from now after the clock is set back.
- **An update from v12.0.0.** A notice that named no entry is handed to each enabled entry once, with its text, and stays ignored where it was. An entry whose own stores do not bear it out takes it down, also after a second start before the first whole cycle has ended.
- **A notice whose evidence takes longer than a cycle** (a dead mode entity, a silent sensor, an ignored write, a refused disinfection switch, no plan yet) stands over a reload until a reading says its cause is gone, and goes when the person changes the setting it names.

`setpoint_check` takes readings and settings and returns findings; the arbiter reads the entities and `issues` writes (#5460). It names no `hass` and imports without Home Assistant, so it leaves the one-name exception list of `tests/doc_claims.py`. The test of D6-s6-03 stays and holds: what it asked of the release is now asked of the next whole cycle.

## Known limits

- A held disinfection cycle's stall stop still lasts a clock step longer; the twelve-hour bound ends it.
- `solve_failures` and `solve_worker_fallback` handed to a second installation whose optimizer is Off stand until it solves.
- A cut-off disinfection cycle's notice handed to the other of two installations stays until that one's next good cycle.
- A house with a tank sensor whose own cycle fell short keeps the text it was handed until its next good cycle.
- An installation whose update runs on a Home Assistant without the call to ignore a notice shows an ignored one again.

## Head

`6a407a5f0d3ff32e03dae940ebb25a958358d17a`

## Figures

`dev/audit/harnesses/notice_lifecycle.py`, at main `4a56951fdb` and here:

| what it counts | main | here |
|---|---|---|
| notices left after the entry is removed, of 6 | 6 | 0 |
| notices an unload deletes | 4 | 0 |
| notices left with their feature off, of 5 | 3 | 0 |
| one entry's notice overwritten by another's | 1 | 0 |
| writes offered to a house without hot water | 1 | 0 |
| control: notices standing with the feature on, of 5 | 5 | 5 |
| control: writes offered with hot water on | 1 | 1 |

- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/notice_lifecycle.py`; with `--perturb` the first two rows read 6 and 4 again.
- The finders' harnesses of round 13, run in both trees:

| harness (finding) | main | here |
|---|---|---|
| `h78_dhw_setpoint_when_off.py` (D12-s2-78), notices with hot water off | 1 | 0 |
| `h71_dhw_off_legionella.py` (D12-s1-71), leaked signals | 4 | 0 |
| `h6_finding_probes.py` (D17-s3-74), repeated message | 1 | 0 |
| `h_m3_staleness.py` (D1-s2-74), ages clamped to 0 | 3 | 0 |
| `h_repair_issues.py` (D10-s2-71), overwritten; peers wiped | 1; 1 | 0; 0 |
| `h_repair_issues.py` (D10-s2-72), deletes | 4 | 3 |
| `repairs_lifecycle.py` (D10-s2-01), left after removal | 6 | 0 |
| `layering_rank0_glue.py` (D7-s4-74), layer faults | 1 | see the score |
| `c3b_rescue.py --summer` (D17-s1-04), rescues lost | 3 | 3, see below |

Five read differently here, and why:

- `h_repair_issues.py` calls three clears itself, which the unload no longer does; the harness above drives the real unload.
- `repairs_lifecycle.py` stops after its first part, since it looks for the bare id; the harness above holds its second part.
- `h78_dhw_setpoint_when_off.py` calls the old signature, so its control with hot water on reads 0 here; the harness above has the control at 1.
- `layering_rank0_glue.py` edits a line that is gone. The score reads the fault: `layer_violations` 1 to 0.
- `c3b_rescue.py` runs on a stub that closes every started save without running it. With the stub running it, main loses 3 of 3 rescues and this head 0 of 3, and a booster that never runs records none.

Clock set back 3 h, minutes at e93b801c and here (unstepped): fault hold let go 160, 0 (0); ignored write 185, 6 (5); hot-water stretch 271, 92 (91); lost switch 210, 31 (30); frequency rewrite 185, 6 (5); cycle bound 900, 780 (720). Checks in `tests/features_surface.py` and `tests/features_dhw.py`.

## Null control

`python3 dev/audit/harnesses/r13_notice_house_null.py --before <main>` compares 48 kinds of house with main: one floor and two; a tank with disinfection, a tank without, a combi store, no hot water; no mixing valve, one watched, one controlled; a buffer and none. It compares every published value, every sensor, every field of a 12-quarter plan and the notices.

- 36 houses with hot water: nothing differs.
- 12 without: only the window, whether one is open now, the hold, the next window and the disinfection state differ. No plan value does.
- All 48 move when the heat loss is changed by one part in a billion, so the comparison sees.

The goldens say the same: four fixtures without hot water are claimed in `tests/golden/claimed_drift.txt`, nine values each, and no other moves.

The cost of a cycle: `tests/cycle_lane.py` passes, every one of its 30 checks. The nearest to a limit is the plain one-zone house with 12898 loop calls of 12932.

## Mutation proof

The fix's own revert, `python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'python3 tests/features_surface.py'`:

- `PROOF custom_components/heatpump_optimizer/repairs.py:80 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:2763 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/power_guard.py:130 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

At the head, against e93b801c, `LINE_REVERT` is PROOF at coordinator.py:3848 and :7709, disinfection.py:237, pump_arbiter.py:1396 and :1596, issues.py:264 (features_surface.py) and legionella.py:550 (features_dhw.py).

Every mutation site the diff adds is killed by a gate script and pinned.

## Architecture score

Architecture score: dS +1.0028 IMPROVES

`layer_violations` 1 to 0 (+1.0000), `coord_footprint` 2070 to 2066 (+0.0028): the arbiter's check for writes that do not hold takes its record and inputs, no longer the coordinator: `python3 tools/audit/archscore/score.py --diff origin/main`. No tripwire rises. Entities, services, options and card pages are the same 92, 18, 43 and 5.

No budget is raised. `max_class_loc`, `class_excess_loc` and `module_excess_loc` are recorded down. No metric rises.

## Root cause

Process state (a): no rule said how long a notice lives. Each writer chose, and the class grew by one site at a time. Now one module decides, and four standing checks hold it: a registry rule that only `issues.py` writes the registry, the census that every notice names its entry, a census over the set-point check's hot-water findings, and one over the notifier's detectors. They run in scripts the gate runs already and add seconds.

## Unpinned sites

None: `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` counts 0.

## Red checks

none

## Forward-carry

- #4746's class, a warning repeated each cycle: its last known site is D1-s3-02, which that group holds in `dev/programme/rosters/wave-r13-groups.json`. Carry: R13-SEAM-FEEDS
- From the group's carry, the windows one-sided in elapsed time: all six are fixed here, each in the check "a limit on elapsed time does not last the step longer". Carry: dismissed: fixed in this change
- From the group's carry, an old plan that reads fresh after the clock is set back: its age is unknown here, and it was never trusted for the whole step, since every cycle's first step stamps it anew. Through whole cycles in which each solve, or each price fetch, fails, it is called stale after 120 minutes with the clock left alone and after 150 with it set back 1, 3 or 12 hours. Carry: dismissed: one interval at most
- From the group's carry, four findings without a text: the source names neither an id nor a place, so there is nothing to check. Carry: dismissed: no text exists
- False notices after a restart before the first whole cycle, and the release of an override set again to the same end: fixed here. Carry: dismissed: fixed in this change
- After going back to an earlier version the persistent notices stay up, since that version looks for the bare id. A released version cannot be changed; they are judged again at the next update. Carry: dismissed: no change here can reach it

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
