Three limits on the heat pump get one home each, with a reason the plan and the card can name: a power limit another automation sets, the main fuse over everything a person or the code starts, and the mold guard's floor from a slow mean of the moisture indoors.

Design: `design/r13-caps-and-floors` at a2e3bc40d3fd, approved in `probe/pre-t-review-design-r13-caps-and-floors-3`; its eight notes are built here. Decision: ADR-R13-005.

## What changes for a house

- **A power limit from another automation** (new optional field, W, kW or MW). Each plan holds it for as long as the plan may stay in force (three intervals, at least 90 minutes). It ends when its entity is unavailable or has not been written for 6 hours, 30 minutes for a sensor that reports at regular times. A new limit asks for a new plan only where the plan in force would break it by more than 0.1 kW, or where one that held it is lifted.
- **A limit under the pump's lowest level** stops the pump. Two hours before the rooms or the tank would leave their floor the pump runs at its lowest level; a repair notice says so and for how many hours.
- **The main fuse** now also holds a boost, the Boost and Comfort modes and a measuring experiment. Where it leaves less than the pump's lowest level they wait, and the action says `idle_fuse`. Before, each of them switched the pump on with the fuse full.
- **A boost a person starts** passes another automation's limit; the card and one notice say by how much and at what cost.
- **The mold floor** follows a mean of the vapour pressure, plain over the first day and slow after it, each humidity paired with the temperature beside it (new optional field). The temperature factor's help text says which floor it gives.
- A house that sets neither field and holds a steady humidity keeps its plan and its floor to the byte.

On updating: both fields are empty. The store has no mean, so the first humidity reading sets it, which is the floor the home had. Going back to v12.0.0 ignores the stored mean.

## Head

3bcb846946e032bc865ab5e4a869f553d39e9653 on `origin/main` 307d9a2dff98 (the release bundle and the loop-cost repair merged), the base of every comparison here.

## Mutation proof

Each of the 158 mutants the inventory draws on the added production lines was run alone against the R13-CAPS-AND-FLOORS section of `tests/features_plan.py`: 154 redden it, 4 survive and are triaged as equivalent (three `if TYPE_CHECKING:` guards, green under `tests/typing_ruler.py`; the merge in `effective_windows`, whose triage moved with the function). `python3 tests/mutation_table.py --scope changed --max 0` prints 0 unpinned sites.

On the base the section cannot start: `ceilings`, `power_limit` and `moisture` do not exist, so the check "a limit ends with its source" is red there by import. At the head, `GUARD_OFF` on `power_limit.published`'s source, `RETURN_DEL` on `now_kw` and `CMP_BOUND` on the memory each redden it.

## Null control

96 houses with both fields unset (the twelve of `dev/audit/harnesses/r13_solve_inputs.py`, ten with the mold guard at 45, 62 and 70 %, and the base's own matrix rows): the configuration, house and inputs of every plan hash the same on both trees. The matrix rows are the base's on both sides, since two more options re-deal the covering array.

`tests/env_drift.py --all`: 56 of 57 scenarios identical; `config_flow` gains the two fields and is claimed.

## Architecture score

`tools/audit/archscore/score.py --diff origin/main`: dS +0.0000 NULL, no metric rises.

No budget is raised; three fall (`class_excess_loc`, `max_class_loc`, `module_excess_loc`). What paid: the hot-water window rules left `DhwPlanner` for `dhw_schedule.py`, where the limit reads them too.

## Figures

Measured before the last repairs, which changed no line of `ceilings.py`, `optimizer.py` or `solve_record.py`; the first and last were repeated after them.

- New plans a source that writes every 5 s asks for in two hours, and minutes drawn over the limit: 5 and 1 on a modulating pump, 12 and 3 on an on/off one; asking at every change: 120 and 61, 120 and 26. `points.py often` of the design, on the real coordinator.
- Two winter days, on/off pump, a limit of 0.5 kW that always stands: 111.77 SEK, lowest room 18.74 °C, no cold tap; without a limit 83.16 SEK. `cf_built.py` of the design on `tests/house_plant.py`.
- The same with the weekly hygiene cycle due: 113.87 SEK, tank to 64.5 °C, lowest room 18.77 °C.
- One write of 0 kW: one cycle in Auto, none in Comfort, Boost and Off, one where solves fail after it. The section's own check.

## Red checks

none at this head; the branch has no pull request, so no CI history is read here. Run locally, earlier heads were red, and each is repaired:

- `tests/class_ratchet.py`: a registry that held an unloaded coordinator, and orderings of zoned times in the repeated autumn hour; both pinned in the section.
- `tests/finite_boundary.py`: markers that are not finite. `tests/cycle_lane.py`: a cycle over its call count. `tests/card.mjs`: a rule the card writes once, written twice. Each script is its own pin and the cheapest detector: one to four minutes, run by the scoped gate.

## Forward-carry

- `dev/programme/rosters/wave-r13-groups.json`, R13-SEAM-POWER-LOOP (the lead writes it; this seat pushes no roster): `ceilings.lowest_kw(params)` is the one reader of the pump's own lowest level for a ceiling, the relief, the fuse and the notice. Once a held level replaces `min_electrical_power` in a solve's parameters, that function must read the kept own value; the joint check (limit 2.5, own 1.0, held 3.2: no step off) can only be written there. Carry: R13-SEAM-POWER-LOOP
- `tests/cycle_budgets.json`: in `winter/1z/space` main reads 12,810 calls of the 12,932 allowed, this branch 12,897. A group that adds a read to every cycle removes one or breaches it. Carry: R13-SEAM-POWER-LOOP
- R13-SETTINGS-TABLE and R13-INPUT-RANKING each owe a row for `power_limit_entity` and `indoor_humidity_temp_entity`. Carry: R13-SETTINGS-TABLE

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
