One new number setting, "Allowed drop below the minimum at night" (`night_min_offset`, K, 0 to 3 in steps of 0.1, default 0.5), beside the minimum temperature in setup and options, six languages. No migration and no stored version change. The night limit is the minimum temperature less this setting. The form and `apply_schedule` accept a night comfort temperature down to the night limit, and refuse one under it with `night_below_limit`; a zone group keeps such a night figure too instead of raising it to the minimum. The day temperature is unchanged.

Base: 1a1ffae66528975692628821187f5be7e50d9f2c (batch D2 candidate, not yet in main). The repair starts from 3721011e6220c5e4a4a92e7bb10b6c9ba0c3cdbf. Merge main once D2 lands and re-run.

Ruling applied (coordinator for tvofi, 2026-12-26): a night temperature between the night limit and the minimum is now accepted.

Release note: How far the house may fall below the coldest acceptable temperature at night is now a setting (0.5 K unless changed), and the night temperature may be set that far under the minimum.

Behaviour change at the default: a night temperature from `min - 0.5` up to `min` was refused and is now accepted; a stored zone-group night figure under the house minimum is now raised to `min - 0.5` rather than to `min`. A configuration with a minimum of 24.5 (limit 24, the night selector's top) now has the night limit demanded, where it was exempt.

Readers of the night comfort value: `get_comfort_temp` and the solve's targets pass it through; `get_temp_bounds` lowers the night floor by the same setting, so a target in the band is not under it; the solver's comfort normaliser already floors `target - floor` at 1 K (margins and the mold floor can raise the floor above a night target, as they can above any target); away sets the night target with its own floor; holiday figures are exempt as before; `zone_solver` clamped group and house night figures to the minimum: fixed. `rooms`, `slot_drivers`, curve tracking read floors or pass the value through. Card shows no night floor.

Rules and constants added:
- `DEFAULT_NIGHT_MIN_OFFSET = 0.5`: the previous literal.
- Selector 0..3 step 0.1 K: the brief's range.
- `night_below_limit`: the plain message; without it the older band sentence is shown.
- `round(..., 2)` on the limit: 19 - 0.1 in binary must not call 18.9 below the limit.
- One rule in `zone_solver`: a night figure's lower edge is the band's less the night offset. Without it a zoned install silently raises the accepted value to the minimum.
- Night limit demanded only while the night selector reaches it: the existing satisfiability rule, now keyed on the limit.

## Head

df12bb7e673355569dce3f13c76e9da867dd0519

## Mutation proof

Failing first, on 3721011e: `features_model` (band values refused; zone night raised to 19; day case also carrying the night refusal) and `config_flow_steps` (4 checks) were red.

Hand mutants, each restored, against the night-limit block of `tests/features_model.py` (null run: 0 red):
- a group's own night figure clamped at the minimum again: 1 red (zone groups keep a night figure down to the limit).
- the house night figure clamped at the minimum again: 1 red (same check).
- the day figure gets the night offset: 1 red (day figure still kept at the minimum).
- `night < night_limit` to `<=`: 2 red.
- a night under the minimum refused again: 3 red.
- the holiday pair given the night limit: 1 red.

Seven pins of lines that no longer exist are removed (six of `comfort_band.py`, one of `get_temp_bounds`); the new lines are unpinned here and left to CI's pin autofix.

## Unpinned sites

This repair's (all in `comfort_band.py`, driven by hand mutants above, left to CI's pin autofix):
- the day-band line, `night_limit is not None and day < minimum or day > maximum`: BOOLOP, CMP_BOUND (two), GUARD_OFF.
- the night-limit line, `night_limit is not None and night < night_limit <= COMFORT_TEMP_NIGHT_SELECTOR_MAX`: BOOLOP, CMP_BOUND (two), GUARD_OFF.
- `elif night > maximum`: CMP_BOUND, GUARD_OFF.

The other unpinned sites the predictor counts come with the unmerged base D2.

## Null control

No plan input moves for an install whose night temperatures are at or above its minimum: `tests/golden.py` in drift mode against 3721011e exits 0, no fixture claimed. The day temperature's refusal under the minimum is unchanged (test).

Combination matrix (D12). The value enters a solve as a comfort target and, through the setting, as the night floor.

| axis | how it is served | test or reason it stays |
|---|---|---|
| one zone | target passed through, floor `min - offset` | features_model night-limit checks |
| zone groups without own night figure or minimum | house value kept | zone check, group a |
| zone groups with own night figure | kept down to the limit | zone check, groups b, c |
| zone groups with own minimum | house night kept down to group minimum less offset; the stored group spec still requires its own night at or above its own minimum | zone check, group d; the spec is not written by the setup or options form |
| day figures, per group | clamped at the minimum | zone check |
| weekend pair | as everyday | config_flow_steps weekend checks |
| holiday pair | no lower edge, as before | holiday check |
| away, economy widening, open window | setback and widening order unchanged | away clamps targets and floor together; widened clamp test |
| emitter kinds, valves, stores, heat sources, actuators, hot water, cooling, optional sensors | none reads the night comfort value or the minimum differently | unchanged |
| `apply_schedule`, repair notice | same rule (`comfort_band.violations`) | entities band cases, features_plan variants |
| climate target slider | judges the target only | unchanged |

Not done: no independent-plant before/after per row for a night value in the band. No row's plan moves for a previously accepted configuration except a zone group whose own night figure is under the house minimum and has no own minimum.

## Figures

- Scoped gate at b08d953bb1 (`GOLDEN_REF=3721011e`, 42 scripts, 2 scoped out): 13 scripts red. Each red script except `arch_score_head` was run on 3721011e too (`typing_ruler`, `structure`, `doc_claims`, `optimality`, `stress`, `entities`, `features*`): the one check red only here (`features_plan` comfort-contradiction variants) is fixed, and `features_plan` then fails the same names as the base. `entities` on the base ended with exit 137 after its checks. `arch_score_head` was killed for memory: unverified.
- At head: `config_flow_steps` green, `features_model` 2 red (both on base), `features_plan` 9 red (same as base), `doc_claims` 1 red (on base).
- structure: class_excess_loc +111, module_excess_loc +331 over budget, as before this repair; base D2 +109 / +322. No budget raised or re-recorded.
- architecture score, 1a1ffae6 to head: `Architecture score: dS +0.0000 NULL`. Run one metric group per process (`score.py --diff` is killed for memory on a 15 GB box). `hub_solve_writes` is killed on both trees even alone: not measured. A first measure read -0.1699 (`params_over_10` 7 to 8, `_pair_violations`); folding `floored` into an optional `night_limit` removed it.

## Red checks

- `structure`, `typing_ruler`, `doc_claims` (combi repair's README home), `optimality`, `stress`, `entities`, `features`, `features_surface`, `features_inputs`, `features_model`, `features_dhw`, `features_plan`: red at the base 3721011e with the same check names (see Figures).
- `features_plan` comfort-contradiction variants: red from this change, fixed; the cheaper detector is that script, run by the scoped gate before handoff.
- `arch_score_head`: killed for memory; unverified.

Publication: `body_push.sh` refused only on predicted reds from the unmerged base D2 (main has moved and the base does not merge into it; D2's stale and unpinned mutation sites; five under-scoped closure recordings), so this body is on `refs/heads/handoff-wip/r12-owner-night-minimum-body`.

## Forward-carry

none

## Friction

`tools/audit/archscore/score.py --diff` needs more than 15 GB on this tree.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
