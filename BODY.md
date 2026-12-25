A house can be split into zone groups from setup and from Configure, and the AI setup assistant can propose them. The shape is ADR-R12-032; no design round was owed.

stacked on 8846b9404fddc30afd8907abf46436edc0d83bc1 (`handoff-wip/r12-batch-d-solver`), merged into the first round's head f756df06684d. Batch D's final head is merged later, and main with it. Main at 638ef80fdb (v11.1.0) conflicts with this stack in the card file, `docs/dashboard-card.md`, `tests/features_surface.py` and `tests/golden/claimed_drift.txt`. It is not merged here: the stack is batch D's to bring up to main, and the claims in conflict are the batches'. Everything below was read without v11.1.0.

**Release rule.** No release may let a user store zones before the zone solver (R12-NZONE-SOLVER, in batch D) is in it. Nothing in this diff enforces that: the editor, the wizard and the assistant all store zones as soon as they ship. This group lands after batch D and never before it (ncf-4).

**Third round**, on the blocked review of 8ddde99a (`probe/pre-nzone-config-flow-8ddde99a-local`). The class is repaired, not the two cases: a stored zone holds only what the user answered for it.

- **ncf-8: what is not an answer is the house's, read anew.** A save copied the house's comfort band, air mass, slab and inter-zone conductance into every zone. Now it stores the answers and one flag, `from_house`. `zone_solver.with_house_band` moves the house's margins to the zone's own target from the configuration in force, so a what-if ask follows too. `zone_groups.in_house` splits the masses, the slab and the conductance each time the thermal parameters are built, so the thermal parameters service follows before the entry is read again. The plumbing was already read so (`in_plant`). The night target is no longer filled in from the day target either: an empty field stays empty and keeps the day target.
- **The enumeration.** `tests/features_surface.py` names every field of `ZoneGroupSpec` as the user's answer or as derived; a new field that is neither is red, and a save that writes a derived one is red. It then changes each house setting under stored zones and compares with zones saved fresh, at once and after a second save. The settings are the band's four, five masses, the slab's transfer, the exchange, the zone choice, the layout, the valve and the wood tank. A second check does the same for every number the entry declares, up and down.
- **A copy is refused.** The reader refuses a `from_house` zone that also carries one of the derived figures, and a list where only some zones are `from_house`. A list that states its own figures, as the solver's tests do, reads as before: batch D's rule that a missing bound is the house's own is untouched.
- **ncf-9: each layout has its own drawing.** `topology._zone_places` drew the pipes around the valve from the layout in force. It now draws them from the zones that have a slab. The check goes through `describe_setup`'s catalog in 3 house shapes x 9 plants: no two entries share a drawing, and storing each valid entry gives the layout it draws.
- **ncf-10: Tidy up is bounded.** It weighs every order up to 120 of them, more than a house without zones has. Above that it puts each zone level with what feeds it and swaps boxes while that helps, at most 120 tries. Six zones took 633 ms and take 6 ms, seven took the reviewer 38 s, 32 take 619 ms (one run each in Node on this machine, not a phone).
- **ncf-11, ncf-12, ncf-13.** The harness's low-ceiling arm states both bounds, as the old save did; more repeats for its noisy rows are not taken here. This body is rewritten. The sites are listed and the ones this round adds are pinned.

One limit stays: while the house is away or on economy, a what-if ask that changes the house's band does not move the band of a zone with its own target. The zones' figures are settled before the ask there, as batch D has it for a stored bound.

**Second round**, on the blocked review of f756df06 (`probe/pre-nzone-config-flow-f756df06-local`):

- **ncf-1 and ncf-2: the bypass follows the plant.** A stored zone said for itself whether its circuit goes around the mixing valve, and the layout was read back from that. The entry's layout, valve and wood tank now decide it each time the entry is read (`zone_groups.in_plant`, called by `ThermalParameters.from_config`), and a save stores no claim. A changed layout, a removed valve or an added wood tank reaches the plan at the reload the change causes. The other repair, rewriting the zones at each write that touches the plumbing, needs every present and future writer to remember it.
- **`apply_topology`** counted the one-zone or two-floor answer, which stored zones replace. It refused the direct slab to a three-zone house whose old answer was one zone, while the card offered it. It now asks what the card's catalog asks, `several_zones`.
- **ncf-3: the matrix** changes the plant under stored zones, with the hybrid source and a room's own stove as an axis. See `## Null control`.
- **ncf-6: the plan with zones is measured**, under `## The plan with zones`, and the measuring found a fault of this branch. A room without an emitter got its ceiling from its own low target, 14 C for a cellar held at 12. Its neighbours warm it whatever the target, so the plan let the heated rooms go cold to cool the cellar. Its ceiling is now the house's own highest temperature.
- **The same cellar in the solver.** The mild pull to a target worked downwards too, so a cellar warmer than 12 C still cost something, and the plan held the kitchen 1.07 K under its target on average to cool it. `zone_solver.comfort_terms` now pulls a room without an emitter up to its target and never down; the kitchen then stands 0.39 K under. This edits a file of batch D (R12-NZONE-SOLVER), 16 lines. A house without zones, and zones that all have an emitter, take the arithmetic they had.

- **Editor.** *Thermal model & zones (expert) → Zone groups* lists the zones; a second page describes one: name, room thermometers, what heats it, floor area, heat loss against the rest of the house, a day and a night target. The full wizard opens the same two pages from its zone page, and asks there for the room thermometers, which it asks nowhere else.
- **What is derived.** The house's air mass and slab are split by floor area, its heat by heat loss, and its one inter-zone conductance over the pairs of zones by the product of their areas, each time the entry is read (`zone_groups.in_house`). Two zones get exactly the two-floor model's conductance.
- **A room without an emitter** must have its own day target (the carry from the nzone-solver review, item nz4-1). That review read the plan heating the other rooms to 24.7 C to hold such a room at 21 C. The figure is that review's. What is measured here is that the form, the wizard and the assistant each refuse such a zone.
- **The quick toggle.** One zone or two stays the default and is untouched. While groups are stored they win over it in `ThermalParameters`, so the toggle is hidden then instead of doing nothing; removing all zones brings it back with its earlier answer.
- **`hpo-suggest/1`.** The options assistant can answer one structured setting, the whole list of zones, offered only where room thermometers are configured. Rooms and current zones are numbers: no entity id and no label enters the brief. The review page approves the list as a whole. The setup assistant does not get it, because setup has no thermometers at that point. The format string is unchanged.
- **Stage B.** `actuation_slot` is in no form, string, placeholder or brief, and a stored one survives every edit of its zone.
- **The id `both`** (note of 24 December from fix-nzone-cycle-surface-p2). A room source reads the zone name `both` as every zone, so a group stored under that id could not be named. A new zone called Both, and one renamed to it, never get the id. An entry that already holds it keeps its zones, setup logs in one sentence how to change it, and the next save gives it another id and keeps what no form shows. Refusing it at load would have dropped the other zones of the house with it.
- **D6-s8-01.** A setup reply whose every suggestion is refused was reported as a bad format, pasted or from an AI Task. It now says the reply was read and refused. The rest of that finding stays with its text group. No sentence of the other findings carried to this group describes behaviour this diff changes.

Alternatives that lost: flow mixins, as the assistant has, put every line into two classes already past the size limit, so each open flow holds one editor object and the classes take its step functions, as they do from `settings_index`. Asking for shares in percent makes the household keep a sum at 100; areas and a factor need no sum. A YAML field for the list would have shown the reserved slot. Clearing the stored groups when the toggle changes would delete answers nobody asked to delete.

For the reviewer:

- The model still reads each group's own `bypasses_valve`, so a mixed house can be computed. No form asks for one, so an entry cannot describe it: in the direct layout every slab zone goes around the valve.
- One check changed its meaning: a house meter was refused by a bypass stored on any group, and is now refused by the layout that feeds a group's slab around the valve.
- The questionnaire path of the wizard does not pass the zone page, so an install made that way opens the editor under Configure.
- `services.py` changes in one expression: the staging service reports the current zones in the assistant's form, not as entity ids and labels.
- `tests/hastub`'s select accepts `{value, label}` options, as Home Assistant's does.
- Whether a real AI Task provider fills the nested object field `value_zones` is not measured; the stub only checks its shape.

## Head

3c0fa55666cd8d087458a947e388cb49fca6c7be

Stacked on 8846b9404fddc30afd8907abf46436edc0d83bc1; every figure below was read beside it unless it names another. The red history was not read in this box: the body lint prints `skip red-history` as UNCHECKED here, and the pull request's own `pr-contract` reads it.

## Mutation proof

PROOF custom_components/heatpump_optimizer/zone_solver.py:179 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit

The command: `python3 tools/audit/seat/mutant_run.py --probe --diff 8ddde99a...HEAD --cmd "python3 tests/features_surface.py" --mutant "custom_components/heatpump_optimizer/zone_solver.py:179 LINE_REVERT"`.

Failing first, the new checks on 8ddde99a's production code: 6 of 1205 checks of `tests/features_surface.py` red, among them the enumeration, both follow checks, the running plan and the catalog.

Every mutant `mutant_run.py --list --diff 8ddde99a...HEAD` draws was applied by hand to a checkout and run against the zone checks of `tests/features_surface.py` and `tests/features_plan.py` and all of `tests/features_inputs.py`: 71 of 72 killed. The survivor restores an unused loop name in `zone_solver.zone_configs` and changes nothing.

Of the second round: its `services.py` line, reverted, was killed by `tests/features_surface.py`; of 25 edits by hand all are killed.

## The plan with zones

One household with a kitchen, a bedroom and a cellar, planned twice: as an entry without zones and as the same entry after its zones were saved. Both plans drive the same house, written in the harness and using none of the product's model: its own pump curve, valve, tanks, slabs and rooms at 20 s. A first day settles the house and is not judged. The one number is the bill plus the comfort terms with the product's own weights, less what the heat left in the stores costs to make again. The noise is the spread of the same arm planned at other hours from a start 0.1 K warmer.

42 installs, 0 worse beyond the noise. Installs with missed hot water: 0. Installs with zones and an hour under a room's minimum: 0.

| install | number, without -> with (change, noise) | bill | comfort | kitchen and bedroom, K from target |
|---|---|---|---|---|
| one zone / no valve / no hot water | 112.77 -> 20.24 (-92.53, 19.75) | 17.43 -> 17.21 | 95.35 -> 2.83 | 0.28 -> -0.30; 0.67 -> 0.13 |
| one zone / no valve / hot water | 118.08 -> 23.72 (-94.36, 35.41) | 21.22 -> 20.83 | 96.92 -> 2.64 | 0.28 -> -0.34; 0.68 -> 0.10 |
| one zone / valve / no hot water | 43.95 -> 19.64 (-24.31, 16.39) | 17.74 -> 17.00 | 26.34 -> 2.43 | 0.21 -> -0.52; 0.72 -> -0.00 |
| one zone / valve / hot water | 46.06 -> 23.28 (-22.78, 7.96) | 21.12 -> 20.36 | 24.95 -> 2.74 | 0.20 -> -0.54; 0.71 -> -0.03 |
| one zone / slab fed direct / no hot water | 43.95 -> 21.18 (-22.76, 18.28) | 17.74 -> 16.65 | 26.34 -> 4.37 | 0.21 -> -0.38; 0.72 -> 0.14 |
| one zone / slab fed direct / hot water | 46.06 -> 23.58 (-22.48, 8.10) | 21.12 -> 20.39 | 24.95 -> 2.96 | 0.20 -> -0.49; 0.71 -> 0.03 |
| one zone / valve, smallest tank / no hot water | 33.49 -> 19.83 (-13.66, 8.28) | 18.04 -> 17.37 | 15.67 -> 2.46 | 0.17 -> -0.55; 0.68 -> -0.05 |
| one zone / valve, smallest tank / hot water | 38.89 -> 23.42 (-15.47, 11.55) | 21.47 -> 20.79 | 17.55 -> 2.57 | 0.19 -> -0.50; 0.70 -> 0.00 |
| one zone / 500 l store / no hot water | 95.96 -> 19.40 (-76.55, 15.26) | 17.19 -> 15.90 | 78.86 -> 3.30 | 0.31 -> -0.54; 1.00 -> 0.12 |
| one zone / 500 l store / hot water | 96.93 -> 22.94 (-74.00, 3.53) | 21.09 -> 19.48 | 76.03 -> 3.34 | 0.33 -> -0.55; 1.04 -> 0.13 |
| one zone / wood tank / no hot water | 350.18 -> 20.29 (-329.89, 1.75) | 12.48 -> 12.05 | 332.87 -> 3.11 | 0.71 -> -0.59; 1.40 -> 0.09 |
| one zone / wood tank / hot water | 338.05 -> 23.82 (-314.23, 46.16) | 16.12 -> 15.13 | 317.13 -> 3.38 | 0.69 -> -0.63; 1.38 -> 0.04 |
| two floors / no valve / no hot water | 23.16 -> 20.07 (-3.08, 2.04) | 18.44 -> 17.24 | 4.82 -> 2.67 | 0.06 -> -0.39; 0.55 -> 0.04 |
| two floors / no valve / hot water | 26.98 -> 23.50 (-3.48, 2.15) | 22.08 -> 20.82 | 4.92 -> 2.48 | 0.12 -> -0.44; 0.66 -> -0.01 |
| two floors / valve / no hot water | 20.66 -> 19.44 (-1.22, 0.69) | 17.72 -> 16.74 | 3.00 -> 2.50 | -0.25 -> -0.56; 0.36 -> -0.05 |
| two floors / valve / hot water | 23.98 -> 23.11 (-0.87, 1.59) | 20.80 -> 20.33 | 3.04 -> 2.62 | -0.26 -> -0.53; 0.35 -> -0.02 |
| two floors / slab fed direct / no hot water | 63.11 -> 19.88 (-43.23, 11.05) | 17.01 -> 16.59 | 46.06 -> 3.04 | 0.09 -> -0.47; 0.69 -> 0.03 |
| two floors / slab fed direct / hot water | 47.05 -> 23.49 (-23.56, 35.81) | 21.47 -> 20.36 | 25.68 -> 2.95 | 0.03 -> -0.44; 0.64 -> 0.05 |
| two floors / valve, smallest tank / no hot water | 20.69 -> 19.53 (-1.17, 0.68) | 17.80 -> 16.75 | 2.92 -> 2.54 | -0.25 -> -0.53; 0.33 -> -0.05 |
| two floors / valve, smallest tank / hot water | 24.17 -> 23.20 (-0.98, 1.59) | 21.24 -> 20.46 | 2.94 -> 2.60 | -0.26 -> -0.52; 0.32 -> -0.03 |
| two floors / 500 l store / no hot water | 20.31 -> 19.22 (-1.09, 1.50) | 17.17 -> 15.55 | 3.27 -> 3.42 | -0.25 -> -0.58; 0.50 -> 0.08 |
| two floors / 500 l store / hot water | 24.03 -> 22.76 (-1.27, 2.59) | 20.90 -> 19.19 | 3.30 -> 3.34 | -0.21 -> -0.59; 0.55 -> 0.07 |
| two floors / wood tank / no hot water | 21.46 -> 20.17 (-1.29, 2.65) | 12.94 -> 11.10 | 3.52 -> 3.61 | -0.17 -> -0.64; 0.55 -> 0.03 |
| two floors / wood tank / hot water | 25.16 -> 23.88 (-1.29, 1.86) | 16.50 -> 14.99 | 3.59 -> 3.59 | -0.16 -> -0.65; 0.57 -> 0.02 |
| one zone / no valve / radiators | 106.43 -> 20.83 (-85.59, 86.32) | 18.90 -> 17.87 | 87.69 -> 3.05 | 1.10 -> -0.24; 1.10 -> -0.24 |
| one zone / no valve / floors | 18.81 -> 18.39 (-0.42, 0.80) | 18.31 -> 17.54 | 0.66 -> 0.76 | -0.26 -> -0.20; -0.27 -> -0.21 |
| one zone / valve / radiators | 31.63 -> 20.55 (-11.08, 3.86) | 19.62 -> 17.34 | 12.31 -> 3.18 | 0.95 -> -0.21; 0.95 -> -0.21 |
| one zone / valve / floors | 18.91 -> 18.71 (-0.20, 0.53) | 18.33 -> 18.10 | 0.73 -> 0.72 | -0.42 -> -0.40; -0.43 -> -0.41 |
| one zone / slab fed direct / radiators | 31.63 -> 20.55 (-11.08, 3.86) | 19.62 -> 17.34 | 12.31 -> 3.18 | 0.95 -> -0.21; 0.95 -> -0.21 |
| one zone / slab fed direct / floors | 18.91 -> 18.34 (-0.57, 0.35) | 18.33 -> 17.82 | 0.73 -> 0.65 | -0.42 -> -0.29; -0.43 -> -0.30 |
| one zone / valve / hybrid source | 53.90 -> 48.57 (-5.33, 12.99) | 46.76 -> 41.09 | 7.48 -> 7.48 | 0.65 -> 0.65; 1.56 -> 1.56 |
| one zone / no valve / stove in the bedroom | 134.02 -> 18.34 (-115.68, 45.88) | 15.33 -> 14.91 | 118.75 -> 3.38 | 0.08 -> -0.75; 0.78 -> -0.07 |
| one zone / valve / stove in the bedroom | 60.29 -> 18.05 (-42.24, 19.54) | 15.55 -> 14.88 | 44.77 -> 3.11 | 0.01 -> -0.86; 0.81 -> -0.12 |
| two floors / no valve / radiators | 27.53 -> 20.46 (-7.07, 3.54) | 19.47 -> 17.77 | 8.12 -> 2.88 | 0.70 -> -0.32; 0.70 -> -0.32 |
| two floors / no valve / floors | 19.90 -> 17.78 (-2.12, 1.08) | 18.93 -> 16.42 | 0.73 -> 1.02 | -0.10 -> -0.09; -0.10 -> -0.10 |
| two floors / valve / radiators | 24.56 -> 20.22 (-4.34, 3.13) | 18.23 -> 17.15 | 6.22 -> 3.04 | 0.44 -> -0.26; 0.44 -> -0.26 |
| two floors / valve / floors | 19.86 -> 18.61 (-1.24, 0.68) | 19.08 -> 17.97 | 0.90 -> 0.76 | -0.58 -> -0.44; -0.59 -> -0.44 |
| two floors / slab fed direct / radiators | 28.47 -> 20.22 (-8.25, 1.19) | 18.69 -> 17.15 | 9.68 -> 3.04 | 0.68 -> -0.26; 0.68 -> -0.26 |
| two floors / slab fed direct / floors | 18.36 -> 18.22 (-0.14, 0.57) | 17.83 -> 17.66 | 0.61 -> 0.67 | -0.31 -> -0.27; -0.31 -> -0.28 |
| two floors / valve / hybrid source | 52.26 -> 48.91 (-3.34, 3.53) | 44.93 -> 41.40 | 7.40 -> 7.40 | 0.64 -> 0.64; 1.56 -> 1.56 |
| two floors / no valve / stove in the bedroom | 22.62 -> 18.16 (-4.46, 5.37) | 15.67 -> 14.76 | 7.13 -> 3.34 | -0.28 -> -0.79; 0.52 -> -0.11 |
| two floors / valve / stove in the bedroom | 18.67 -> 17.95 (-0.72, 0.62) | 15.64 -> 14.61 | 3.18 -> 3.27 | -0.48 -> -0.84; 0.39 -> -0.10 |

Controls and repeats, the same command with the option named:

- `--same`, both arms planned without zones, two floors / no valve: change +0.00.
- `--low-ceiling`, the cellar's ceiling as a save wrote it in the first round, one zone / valve: 43.95 -> 1046.77, with 36.5 room-hours under a minimum. The repair is what removes that.
- `--step 15`, the product's own step, two floors / wood tank: 23.77 -> 22.68 (-1.09, 3.46).
- `--nulls 4`, four runs per arm, the two hybrid rows: 54.79 -> 48.21 (-6.57, 13.50) and 52.37 -> 49.26 (-3.11, 13.29).

Earlier versions of the harness read some rows as worse, and each time the cause was found before the harness or the product changed. The comfort band and the valve's target were guesses of mine and are now the product's own; the boiler followed the plan's figure and now follows the curve, as one in series does; a run was judged from an arbitrary start and is now judged on a settled second day. The cellar's pull was the product's fault and is repaired. The table is one run of the harness at 8ddde99a. It is not repeated whole here, because a save made and read under one band gives the same zones as before: over 27 saves (3 house shapes, 3 plants, 3 sets of house figures) every bound, mass, slab, conductance and share is bit for bit that of 8ddde99a. The control is the band changed afterwards, where the two heads differ (`## Null control`). One row was run again at this head, one zone / slab fed direct / no hot water: 43.95 -> 21.18 (-22.76, 18.28), the figure the review read.

What this does not show. The table plans at 30-minute steps for one cold, clear day and replans every 4 hours; the product plans at 15 minutes and more often. The noise comes from two runs per arm, so a change smaller than it says nothing either way. The large gains come from a plan that sees one or two rooms while radiators, floors and an unheated cellar share the heat unevenly. The kitchen stands somewhat further under its target with zones, and never under its minimum.

## Null control

**The house changed under stored zones, the review's rows.** Kitchen on a slab, bedroom with its own 19 C, cellar without an emitter at 12 C. The value after a second save equals the one at once in every row, at both heads.

| house setting changed | zone field | 8ddde99a | this head | a new save |
|---|---|---|---|---|
| highest 23 to 26 | cellar ceiling | 23 | 26 | 26 |
| highest 23 to 26 | bedroom ceiling | 21 | 24 | 24 |
| highest 23 to 21.5 | cellar ceiling | 23 | 21.5 | 21.5 |
| lowest 19 to 16 | bedroom floor | 18.5 | 15.5 | 15.5 |
| day 21 to 20 | bedroom ceiling | 21 | 22 | 22 |

The null control of the follow check is in the check: each of the settings it names must also move a fresh save, so a setting that reaches no zone is red. The card's 50 recorded states are identical beside 8ddde99a.

An install that stores no zones plans as before: 57 golden scenarios beside 8ddde99a, and beside batch D in the second round, no unclaimed drift and no stale fixture. The one-sided pull is skipped where every zone has an emitter, so those take the arithmetic they had.

**The plant changed under stored zones.** 3 house shapes x 3 heat sources (the pump alone, a hybrid source, a stove in the bedroom) x 9 plants the zones were saved in x 9 plants the entry then holds: 729 cells, none wrong. The 9 plants: no valve, a throttling valve, one tank chosen, slab fed direct, direct chosen and the valve removed, a 500 l store, a wood tank, a wood tank with the direct slab chosen, a wood tank with one tank chosen. In each cell the parameters equal those of zones saved fresh in the new plant, at once and after another save; the layout is the one written down for that plant; the hybrid source is refused for the reason written down for it; and the stove keeps its zone. The pairs with an unchanged plant are the control.

Rows that stay as they are, each with its reason: one stored zone is a one-zone house, which the product gives no direct slab layout; zones without underfloor heating have no circuit to feed around the valve, and run as behind it; the separate slab shunt is known and not selectable; cooling has no plan to compare, because the solver plans heating.

On 57ec0ec716 the setup reply whose only suggestion is refused gives `assistant_bad_format`; here `assistant_all_refused`. A reply that is not `hpo-suggest/1` gives `assistant_bad_format` at both.

Before the id `both` was reserved, the three cases (a new zone, a renamed one, a stored one) all read `both`, and setup said nothing: 2 of 1169 checks of `tests/features_surface.py` failed. An entry with other ids logs nothing.

An install that stores no zones: finishing the editor empty writes no key in any cell of the matrix; without room thermometers the assistant's catalog, brief, prompt and AI Task structure are the same bytes as before; one golden moves, `config_flow`, float-free, claimed and recorded, and no other does.

D12 matrix, the axes this diff reaches: house (one zone, two zones on, two zones from the floor keys) x plant (no valve, throttling valve, slab fed direct, buffer as store, wood tank) x hot water (off, on), 30 cells. In each, three zones (underfloor, radiators, no emitter with a target) go through the editor; the stored groups load, a rebuild from them changes nothing, the slab mass and the inter-zone conductance add up to the house's, the bypass follows the plant, and removing them gives back parameters equal to those before. One further check holds that the cells reach both values of each axis. `tests/features_surface.py` drives them.

## Figures

- Plant changes under stored zones, wrong cells of 729: 123 -> 0: `python3 tests/features_surface.py`
- The plan with zones at 8ddde99a, 42 installs, 0 worse beyond the null control: `python3 dev/audit/harnesses/r12_zone_plan_plant.py`
- Goldens: 57 scenarios, no unclaimed drift, no stale fixture: `python3 tests/env_drift.py --all 8ddde99a`
- `python3 tests/features_surface.py`: ALL 1208 FEATURE CHECKS (surface) PASSED
- `python3 tests/features_inputs.py`: ALL 288 FEATURE CHECKS (inputs) PASSED
- `python3 tests/config_flow_steps.py`: ALL 1295 checks PASSED
- `python3 tests/assistant.py`: ALL 217 assistant checks PASSED
- `python3 tests/doc_claims.py`: ALL 489 checks PASSED
- `python3 tests/features.py`: ALL 6489 FEATURE CHECKS PASSED
- `python3 tests/features_model.py`: ALL 658 FEATURE CHECKS (MODEL SEAM) PASSED
- `python3 tests/optimality.py`: ALL 116 OPTIMALITY CHECKS PASSED
- `tests/features_plan.py` stops on `AttributeError: 'types.SimpleNamespace' object has no attribute 'builds'` in the combi exchange, with two checks red before it; 8846b9404f stops at the same line with the same two. Its zone checks lie after that line, so they were cut out with what they import and run alone: none red at 8ddde99a, none red here
- `tests/entities.py`: 1569 unpinned sites against a cap of 779, 1 of 3342 checks red; 1585 at 8ddde99a
- `tests/harness_headers.py`: 3 of 119 red, the same 3 as at 8846b9404f
- D6-s8-01, a setup reply whose only suggestion is refused: `assistant_bad_format` -> `assistant_all_refused`: `python3 tests/assistant.py`
- D12 matrix of the first round, 30 cells, none wrong: `python3 tests/features_surface.py`
- `python3 tests/structure.py`: passes; no budget raised, none re-recorded this round
- `python3 tools/pr/ci_predict.py --base origin/main`: the conflict with main named above, and the unpinned sites
- Six ledger pins are deleted: batch D's `_multi_start_minimize` GUARD_OFF 8be52d9d#2, and five of `zone_groups.py` whose line this round rewrote; the rewritten lines are pinned anew
- The rest of the scoped gate, each by its own command and green: arch_score_head, backtest, block_duty, boost_drift_replay, boost_duration, card, card_drift beside 8ddde99a, class_ratchet, cycle_lane, debug_collect, deployment_shape, edge, features_actuation, features_cycle, finite_boundary, golden, guard_pins, manual_plan, md_tables, plan_view, solar_alignment, validate, wood_advisor: `python3 tests/closure.py select --diff 8ddde99a`

## Unpinned sites

The sites this group adds beside batch D's 8846b9404f and has not pinned. Beside main the stack adds more, listed by its own members.

- custom_components/heatpump_optimizer/assistant.py:341 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:367 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:369 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:385 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:458 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:486 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:494 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:576 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:576 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:685 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:965 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:971 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:975 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:977 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:989 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:989 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:226 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:259 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:264 GUARD_OFF: no behaviour: without_zones on a catalog that holds no zones is the same catalog, so the second render raises the same ValueError
- custom_components/heatpump_optimizer/assistant_flow.py:266 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:359 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:399 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:399 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:401 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:415 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:418 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:423 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:425 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:1198 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/entry_config.py:125 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:30 GUARD_OFF: no behaviour: a TYPE_CHECKING import guard
- custom_components/heatpump_optimizer/zone_answers.py:59 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:64 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:74 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:91 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:93 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:95 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:97 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:97 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:99 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:99 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:101 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:101 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:103 RETURN_DEL: no behaviour: falling off the end returns the same None
- custom_components/heatpump_optimizer/zone_answers.py:111 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:125 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:127 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:132 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:134 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:172 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:196 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:209 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:211 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:217 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:220 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:223 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:227 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:230 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:232 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:236 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:236 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:239 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:243 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:243 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:253 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:258 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:261 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:263 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:265 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:46 GUARD_OFF: no behaviour: a TYPE_CHECKING import guard
- custom_components/heatpump_optimizer/zone_flow.py:71 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:73 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:92 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:95 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:116 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:128 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:128 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:131 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:147 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:152 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:154 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:158 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:160 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:163 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:163 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:164 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:171 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:179 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:181 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:183 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:196 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:199 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:202 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:213 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:219 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:233 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:238 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:246 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:258 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:261 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:261 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:263 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:267 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:272 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:276 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:281 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:289 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:293 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:298 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:300 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:304 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:310 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:313 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:318 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:323 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:330 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:336 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:341 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:341 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:353 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_groups.py:348 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_groups.py:349 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_groups.py:349 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_solver.py:306 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_solver.py:374 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_solver.py:375 CLAMP_DROP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:209 CMP_BOUND*2: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:220 CMP_BOUND*2: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:253 CMP_BOUND*2: killed by this diff's tests, pinned by mutation-autofix

## Red checks

- `tests/entities.py`, "the unpinned total may only fall": 1569 unpinned sites against a cap of 779, 1 of 3342 checks red; 1585 at 8ddde99a. The sites this group adds are listed above, the rest are the base's, and `mutation-autofix` pins the killed ones once the pull request exists. The cheaper detector exists and ran: `python3 tools/pr/ci_predict.py --base origin/main` names them before the push.
- `tests/features_plan.py`: inherited. Two "combi: the exchange" checks are red and the script then stops on a missing `builds`; 8846b9404f does the same. The zone checks after that line were run alone and pass (`## Figures`). The cheaper detector is that suite's own run at the batch.
- `tests/features_dhw.py`, "#4437 (combi store): away, a due legionella cycle": inherited, 1 of 81 at both. The same detector.
- `tests/typing_ruler.py`: inherited, one `no-any-return` at both. The same detector.
- `tests/harness_headers.py`: 3 of 119 red, the same 3 as at 8846b9404f. The same detector.
- `tests/stress.py`: inherited, read in the second round at 8ddde99a and not run again: 7 of 136 at both: `light_new/winter` over its cost budget (62.1x here, 67.4x on batch D, against 55.0x), four coverage checks because 43 of 54 scenarios are planned differently from main's baseline, the memory peaks, and "shoulder: cheaper than holding the setpoint" (4.76 against 3.96 at both). The stack causes them, not this diff; the nightly run is the cheaper detector.
- `budget-raise-gate`: inherited. Beside main the stack changes the recorded spans of `tests/features_frozen_budgets.json`, which the gate reads as a raise. Beside batch D this branch leaves that file as it is and moves three rows of `tests/structure_budgets.json`, all down. The gate itself is the cheapest detector.
- `tools/pr/prepr.sh` step 3f9, inline walks: inherited, `duty_switch_seeded_descent.py` without its thread pins, as under `tests/harness_headers.py`.
- `tools/pr/prepr.sh` step 7d: beside main it counts the stack's unpinned sites and asks for them as well. This body lists its own.
- `tests / mutation` at this head: red by construction on the sites under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Architecture score

dS +0.0000 NULL beside 8ddde99a: `python3 tools/audit/archscore/score.py --diff 8ddde99a HEAD`. The second round read the same beside 8846b9404f.

## Raise justification

This branch raises nothing, and nothing here asks for or claims a raise. The one the gate reads is batch D's, in `tests/features_frozen_budgets.json`; it is that batch's to justify and tvofi's to approve.

Payments tried: none is owed by this diff; it lowers class_excess_loc, inherited_excess_loc and module_excess_loc.

The score below is the whole stack's beside main, as the lint measures it. It worsens, and batch D carries all of it: `score.py --diff` from the merge base 2d960d0901 reads +2.3443 WORSENS on 8846b9404f alone and on this head alike. Beside batch D this branch reads +0.0000 NULL.

Architecture score: dS +2.3443 WORSENS

## Approval

No policy file is touched. No budget is raised. No approval is claimed here.

## Forward-carry

- The option rows of the zone editor are built by `zone_flow.py`, not by the option registry, because a list of zones has no single field. A declarative options schema has to take them as a page of its own kind. `Carry: R12-MOVE-M4-OPTIONS-SCHEMA`. Carry: dismissed: that group is on the round-12 roster branch, which this check does not read, so its brief is told in the return
- The card, `ROADMAP.md` and the README's feature text do not name zone groups yet. `Carry: R12-NZONE-CARD-DOCS`. Carry: dismissed: on the round-12 roster branch too, whose brief already owns those files

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
