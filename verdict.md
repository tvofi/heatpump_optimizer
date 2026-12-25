Fix review: blocked 8ddde99af53744278ed3fa97a22652e512f0be38 stale-layout: with zones stored, the house's changed comfort band never reaches a zone with its own target, a second save does not help, and the card cannot pick the direct slab

pending-ci: gate

Round 2, a delta review. Read: `git diff f756df06 8ddde99a`, which is the merge of batch D (8846b9404f) and nine commits of this group. Of the merge only the resolution was read; batch D has its own reviews. The harnesses below are the reviewer's own unless said otherwise. This return may hold one evidence file, so each is described where it is used.

## The first review's findings

- **ncf-1, resolved.** `zone_groups.in_plant` sets the bypass from the entry's own layout, valve and wood tank at each read. Own harness: three zones (floor heating, radiators, no emitter) saved in one plant, then the plant changed: direct slab, valve removed, wood tank, both at once, from a single tank and from a direct slab. The zones and the layout in force equal those of a save made in the new plant, at once and after a second save.
  Carry: dismissed: resolved at this head
- **ncf-2, resolved.** In the same harness a wood tank added over zones saved with a direct slab gives `two_tank_4way` at once.
  Carry: dismissed: resolved at this head
- **ncf-3, resolved for the plumbing.** The branch now checks 729 before-and-after pairs, with the hybrid source and a stove. The pairs change only the plumbing: ncf-8 and ncf-9 are what they leave out.
  Carry: dismissed: resolved at this head, the rest is ncf-8

## The block

- **ncf-8 (block). A changed comfort band does not reach the zones, and saving them again does not help.** `zone_answers._comfort` copies the house's band into every zone that has its own target. When the zone's targets have not changed it returns the stored copy, so a later save writes the old band again. This is the first review's fault on another set of settings, and settings people change far more often than plumbing. The early return was there at f756df06 and the first review did not see it; this delta edits that very line, adds the ceiling "the house's own highest temperature" to it, and adds to `docs/configuration.md` that such a room "may get as warm as your house's own highest temperature". After a change of that temperature the sentence is false.

  Stored copies after the change, defaults 19 / 19.5 / 21 / 23 C, bedroom with its own 19 C, cellar without an emitter at 12 C. The value after a second save equals the stale one in every row:

  | house setting changed | zone field | stays | a save under the new band |
  |---|---|---|---|
  | highest 23 to 26 | cellar ceiling | 23 | 26 |
  | highest 23 to 26 | bedroom ceiling | 21 | 24 |
  | highest 23 to 21.5 | cellar ceiling | 23 | 21.5 |
  | lowest 19 to 16 | bedroom floor | 18.5 | 15.5 |
  | day 21 to 20 | bedroom ceiling | 21 | 22 |

  What the plan does with it (one 24 h solve, 30 min steps, price peaks morning and evening, manual valve, 300 l tank; a repeat of the last column gave the same figures):

  | case | stale, and saved again | saved under the new band |
  |---|---|---|
  | lowest 19 to 16, bedroom with its own 19 C | 16.13 kWh, cost 12.75 | 10.29 kWh, cost 5.67 |
  | house moved from 21 to 24 C, highest 23 to 26, hall without an emitter | 19.37 kWh, cost 21.53, kitchen 22.69 C | 21.35 kWh, cost 17.47, kitchen 23.02 C |
  | highest 21.5 to 25, day 21 to 23, hall without an emitter | kitchen 21.15 C, bedroom 20.77 C | kitchen 21.94 C, bedroom 21.84 C |

  So a user who lowers the lowest temperature to save money saves less, and one who asks for a warmer house gets a colder one than asked. These are single solves, not a day run in a plant. Nothing is logged or shown.

  Shown: without the early return a second save follows in every row. That is half the repair, as it was for ncf-1; "at once" needs the band derived when the entry is read, or stored as None, which already means the house's own. The check "an unchanged target keeps the stored floor" pins today's behaviour and has to be settled with it. A failing test first, for each of the four band settings, at once and after a save.
  Carry: R12-NZONE-CONFIG-FLOW

- **ncf-9 (block, same class). The card cannot choose the direct slab in a house with zones.** `topology.describe_setup` draws every layout of the editor's catalog from the zones as the layout in force has them. In a single-tank house no zone bypasses the valve, so the entry `valve_upper_direct_slab`, marked valid, has exactly the pipes of `single_tank_valve`. The editor matches the drawn pipes against the catalog exactly, and the earlier entry wins a tie, so the pipe from the tank to the floor zone matches nothing and no other drawing gives the direct slab. No page in `config_flow.py` offers the layout, so what is left is calling the service by hand. The branch's check "the card's layout choice reaches a house with stored zones in both directions" calls the service and never reads the catalog.

  Own harness, `describe_setup`, direct slab drawn the same as single tank:

  | house | single tank in force | direct slab in force |
  |---|---|---|
  | two floors, no zones (null) | no | no |
  | three zones stored | **yes** | no |

  The same at f756df06; the first review missed it. Shown: giving `in_plant(p.zone_groups, layout.key, ...)` to `layout_edges` in the catalog makes all four cells "no".
  Carry: R12-NZONE-CONFIG-FLOW

- **ncf-10 (block). Tidy in the card's layout editor freezes the page with many zones, and this branch makes that reachable.** The orchestrator's note 3 to the fixer (25 December) asks that it be bounded before any form stores zones. The card file is unchanged in this group's commits. `layoutArrange` tries every order of every column, with no limit, and each zone is a box; up to 32 zones may be stored. Own timing of the function lifted out of the card, two boxes in each of the other two columns, box sizes assumed, all zones in one column: 5 zones 1.3 s, 6 zones 4.9 s, 7 zones 38 s.
  Carry: R12-NZONE-CONFIG-FLOW

## What was asked

- **Release rule.** The branch now holds R12-NZONE-SOLVER: 8c4cc058 is an ancestor of this head. It cannot land without the solver, so no release can offer the zone editor without it. There is still no switch in the code; none is needed as long as the branch lands whole.
- **Radiators or floor heating per zone.** The branch does not lock a zone to one kind. Each zone chooses radiators, floor heating or no emitter and may change it later; the delta does not touch this. One zone cannot hold both at once.
- **A room without an emitter is asked for a target.** Unchanged by the delta; the refusals in the editor, the wizard and the assistant are still checked in `tests/features_surface.py`, which passes.
- **Null control.** For an install without zones the group's delta changes no stored value: `in_plant` of no zones is no zones, and the one-sided pull is taken only where a row has no emitter, which no install without zones has. `env_drift.py --all 8846b9404f`: 57 scenarios, no unclaimed drift, no stale fixture; the plan scenarios are byte-identical and `config_flow` moves in 4 claimed leaves.

## Checks at this head

- Mutants, each in its own worktree with `tests/features_surface.py`: `in_plant` returning the groups as stored, red; `apply_topology` counting the two-zone answer instead of the zones, 2 checks red; the pull on both sides for a room without an emitter, 1 check red.
- Green: `features_surface`, `config_flow_steps`, `assistant`, `features_inputs`, `features_model`, `structure`.
- `features_plan`: 2 checks red, both about a combi tank's exchange rounds ("the exchange's rounds build with a planner handed no runs to commit", "the exchange leaves its rounds when a round's plan repeats"). They concern no zone, but the script was not run on batch D alone here, so whose they are is open. The fixer has to answer them.
- `entities`: had not finished when this was written; the one red read until then is the pin cap of ncf-13.
- Red, beside origin/main: `doc_claims`, 1 of 489, the comment ratchet on two docstring sentences in `zone_groups.py`. Neither is in this group's own commits. `harness_headers`, 3 of 119: `duty_switch_seeded_descent.py` and `h9_batch_cost_loop.py`, files this group does not touch. Neither script was run on batch D alone.

## Notes

- **ncf-11 (note). The plan with zones, row by row.** `dev/audit/harnesses/r12_zone_plan_plant.py` is new and answers the first review's ncf-6. It is the fixer's instrument, not an independent one. Its four rows "one zone / slab fed direct" were run again here, 30 min steps, two repeats: none worse, the number falls by 22.76, 22.48, 11.08 and 0.57 beside noises of 18.28, 8.10, 3.86 and 0.35. The seat's log says 42 rows, none worse; that full table was not repeated here. The harness calls a row worse only beyond its own noise, and in the first of these rows the noise is 18.28 on a number of 43.95, so there it could not see a loss below about 40 %. More repeats, or a steadier start, for the rows whose noise is a large part of the number. It also saves the zones and plans under the same band, so it cannot show ncf-8. A plant of the reviewer's own was not built this round; with the block standing it belongs to the next.
  Carry: R12-NZONE-CONFIG-FLOW
- **ncf-12 (note). The body is the first round's.** `handoff-body/r12-fix-nzone-config-flow` still names f756df06, says this base does not hold the solver, and describes a bypass dropped "at the next save".
  Carry: R12-NZONE-CONFIG-FLOW
- **ncf-13 (note). Unpinned mutation sites.** `tests/entities.py` reads 1585 unpinned sites against a cap of 779 at this head. How many come from this group was not measured.
  Carry: R12-NZONE-CONFIG-FLOW

Not run here: `tests/features.py`, the mutation table, the architecture score, `tests/stress.py`, the closures and the full gate. The red history was not read in this box.
