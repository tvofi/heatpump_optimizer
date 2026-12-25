# R12-OWNER-COMBI-LAYERED: a combi store is a hot-water tank on top of a buffer tank

Above the cap. No finder harness: owner report (#3225, #3398, #3529); the evidence is the acceptance harness `d12_layered` at `3cd943a77b`.
Read at `origin/main` `ab7f45c2ad`; the predecessor R12-SEAM-solver-tank-credit at `39aa1f3906` by diffstat only (see section 7). Paths without a folder are under `custom_components/heatpump_optimizer/`. The spike in this commit is the shape, not the build.

**In short**

- **The first candidate holds.** A combi store is planned as the ordinary hot-water tank plus the ordinary buffer tank: one volume split between them, one cooling rate. The one-node store and all its special code go.
- **On layered stores the released option leaves rooms cold and the split does not**: 35.1 K·h under the minimum against 0.1 (acceptance house, two starts, 24 h). Money is 54.5 against 60.8; the cheaper plan is the one that did not heat.
- **One new law, no new rule**: the coil runs through both zones in series. The lower zone preheats, the upper one finishes.
- **Two parts.** Part 0, small and first: the split itself. Part 1: delete the dead code (spike: 23 files, +243/-644).
- **Not met: "no combination worse", read strictly.** Five cells miss slightly more hot water, all listed in section 5. This needs a ruling before the build.
- **Not done: the row-by-row CSV proof.** This box could not download the attachment; section 4 uses the figures the reporter published.

## 1. Owner and shape

One owner, the physical model, `thermal_model.py`; the rest only calls it. `tests/seam_map.json` has no row for this module.

| Where | New | Why there |
|---|---|---|
| `const.py` | `COMBI_UPPER_SHARE = 0.5` | the only new number; section 3 says what it stands on |
| `thermal_model.py` | `combi_zones(values, combi)`, called once at the end of `from_config` | every reader gets two ordinary tanks and needs no combi branch |
| `thermal_model.py` | fields `dhw_effectiveness` (1.0) and `dhw_preheat_effectiveness` (0.0); `dhw_feed_temp(mains, lower)` | an ordinary tank is the same law at 1 and 0 |
| `coordinator.py` | the resolved mains temperature goes through `dhw_feed_temp` before it becomes `dhw_inlet_current` | planned draws, ready energy and tap limits already read that one value |

With V the store plus its potable litres, f the share and eps the stored effectiveness:

- upper tank f·V, lower tank (1-f)·V, both at the whole store's cooling rate, so the shell loss is counted once;
- upper coil `1-(1-eps)^f`, lower coil `1-(1-eps)^(1-f)`: in series they give eps again;
- hot-water set-point no higher than the store's own maximum, as today.

**Before**: the space plan and the hot-water plan exchange heat flux with one node for up to four rounds. **After**: the solver path of any house with two tanks.

**Invariants.** Option off: bit-identical (six solves, and one 24 h life equal in every figure). The two volumes add up to V. The mapping runs once, on configured values. A house that already plans its store as two tanks, as the live install does, keeps its settings and is never asked to change.

## 2. What the candidate does not cover by itself

| Case | Answer |
|---|---|
| **One probe** | It reads the zone it sits in. A lone probe, or two slots naming the same entity, is the upper zone; the lower zone carries on from the last plan, as any tank without a probe does today. One probe and two gave the same figures on the house's own pipes. |
| **Two probes** | Each seeds its own zone. Today the buffer probe wins and stands for the whole store. |
| **Pump mode label** | "Hot water" now means the upper zone only. Heat refused because the top was already hot falls from 38.6 to 10.0 kWh. A fallback in `pump_arbiter.py` ("top warm, so heat the rooms") is **not** added: on the split it removed the last 0.1 K·h and cost more (35.9 against 33.4, one start). |
| **Circuits that draw from the top** | Not modelled: the plan takes the rooms' heat from the lower zone. Not measured either; section 6. |
| **Pump without a diverter; a mixed store** | A charge lifts the whole store, the plan believes half. Planning again each hour corrects most of it; the rest is in section 5. |
| **Wood or solar into the lower zone** | Ordinary external heat to the buffer. With 3 kW unplanned at midday: no missed hot water, 0.0 K·h cold against 3.9 today. |
| **Summer** | Nothing charges the lower zone, preheat falls towards zero, the upper zone does the work: 0.0 kWh missed against 0.71. |
| **Disinfection** | The cycle heats the upper zone. Potable water in the lower coil passes through it on every draw but is not itself heated. The litre limit and the force switch stay. |
| **Exchange between the zones** | Left out. The published overnight cooling (0.15 K/h) leaves about 5 W after the shell loss, near 0.2 W/K, assuming a 20 °C room. |

**Migration.** No question and no new key. The stored type, effectiveness, litres and volume keep their meaning. The refusal `combi_needs_store` goes: the split needs neither a throttling valve nor 100 L. **One refusal replaces it**: the option with a store maximum below the hot-water set-point. A house whose buffer limit was 40 °C for its floor got no hot-water charge at all in the harness, silently.

## 3. The share

0.5 is a default, not a measurement. The drawing of #3225 puts the hot-water return at 765 mm, a little under half height. With the plan at 0.5 and a true share of 0.35, 0.5 or 0.65, rooms stayed within 0.3 K·h on the field set-up; missed hot water was 0.4, 0.0 and 0.0 kWh of 6.5 (today: 0.31, 0.0, 0.0). It can be learned from how far a known charge lifts the top probe. That is a later group, and no question is asked now.

## 4. The published field figures

Share 0.5, store of 572 l (`proto/field.py`):

| Event in #3398 | One node | Two nodes |
|---|---|---|
| Standing: top over bottom, median 24.8 K | 0 K, by construction | carried by the two states |
| Heating run: bottom +2.4 K, top flat | both +1.2 K | bottom +2.4 K, top 0 |
| Hot-water charge: top 43 to 51, bottom under +1 K | both +4.0 K | top +8 K, bottom 0 |

The two-node column follows from putting the same heat in the zone that was charged; it is arithmetic on published figures, not a fit. **Owed:** the same comparison over all 863 rows, by a seat that holds the CSV.

## 5. Closed loop

**Acceptance house**, sums over starts at 6 and 18 h, 24 h each, planned hourly. `even` is money with the end heat priced. Moved prices shift `even` by at most 0.32 in the arms so tested. No row under "layered" misses hot water.

| Store | Plan | under min, K·h | even | starts |
|---|---|---|---|---|
| layered, 21 K | two tanks entered by hand | 1.1 | 55.1 | 22 |
| | combi option today | **35.1** | 54.5 | 12 |
| | split, one probe | 0.1 | 60.8 | 35 |
| | split, whole coil given to the upper zone | 0.2 | 57.5 | 31 |
| layered, 10 K | two tanks entered by hand | 0.4 | 61.8 | 25 |
| | combi option today | **45.8** | 65.3 | 26 |
| | split, one probe | 0.0 | 65.2 | 22 |
| fully mixed | combi option today | 0.0 | 92.8, short 0.70 kWh | 23 |
| | split, one probe | 0.0 | 98.0, short 0.78 kWh | 14 |

**The split costs 5 to 10 % more than the hand-made two tanks**, which is why no such house is moved over. Two reasons are visible: the option holds its minimum at the tap and the hand-made set-up at the probe, and this harness fixes the pump's own set-point at 50 °C while the split asks for just over that, so 10 kWh of its steps are refused. The fixer must check that the set-point written to the pump (`dhw_step_target_c`) is the store temperature the plan asks for.

**Second plant** (`proto/layered.py`, coil 0.85, planned every 6 h):

| Set | Runs | missed kWh, today / split | under min K·h, today / split |
|---|---|---|---|
| layered stores: 15 set-ups, plus shares 0.35 and 0.65 | 21 | 4.28 / 1.49 | 147.1 / 12.1 |
| D12 installs, every 35th of 514 | 15 | 12.5 / 5.2 of 156 | 80.5 / 64.6 |

**Cells where the split misses more hot water**, planned hourly:

| Cell | today / split, kWh | rooms, K·h, today / split |
|---|---|---|
| install 105 | 0.00 / 0.04 | 30.1 / 18.3 |
| install 719 | 0.00 / 0.31 | 22.2 / 7.7 |
| install 837 | 0.00 / 0.10 | 23.6 / 15.3 |
| no diverter | 0.41 / 0.67 | 4.8 / 0.0 |
| fully mixed | 0.08 / 0.21 | 0.0 / 0.0 |

In the first three, today's plan puts nearly all heat in the top and lets the rooms fall.

**Solve time** rises on the 15 installs from 30.7 to 48.4 s in total, because the solver now weighs hot water against space as in any two-tank house. Machine load was not controlled. The one-number rule was not checked.

**Coverage.** One wood install had its wood tank modelled; my own two wood set-ups did not, and count for nothing. Not run: radiators, two probes across the installs, 48 h lives, starts 0 and 12.

## 6. The second requirement: hot water missed while the pump is idle

With the split, a group fed straight from the store takes heat from the lower zone and no longer competes for the top. In the cold two-zone house with a direct slab: 0.0 kWh missed, 0.0 K·h cold (today 7.9). That plant draws low. **A group piped to the top is not shown.** The acceptance needs that row before this requirement counts as met; if it fails, the group's draw belongs in the upper tank's balance, and that is a design question, not a fixer's.

## 7. Alternatives, parts and evidence

**Lost.** *Keep the node and correct the probe* (mean of two): rooms still 3.3 K·h cold on the second plant, and it needs two probes. *Two zones with exchange inside the solver*: keeps the flux rounds this group deletes, to carry about 5 W. *Whole coil to the upper zone*: one field less and 3.3 cheaper on the acceptance house, but at 0.85 it left 4.2 of 6.5 kWh of taps under 39 °C, against none with the series law. *An arbiter fallback alone as part 0*: 1.2 K·h and 40.3, against 33.4 for the split (one start).

| Part | Content |
|---|---|
| **0** | section 1, the one-probe seeding in `tank_levels`, the form's refusal. `combi_tank_active` reads false after the mapping, so the old code is dead but present |
| **1** | the deletion. Spike count: 16 functions, 4 constants, 10 fields, about 45 branches removed; 2 functions, 1 constant, 2 fields added. `archscore`: dS +0.0006, admissible, no metric rises |

**The spike leaves open, for the fixer**: `topology.py:1635` replaces `buffer_cooling_rate` after the mapping, and learned rates do the same; `sensor.py:2925` reads the configured tank volume, not the zone's; the hot-water learner now runs on combi stores; texts for `dhw_split`, `combi_needs_store` and "drawn from the buffer store" are orphaned; `dhw_source` still says `combi`. Class checks: P2 and N-duplicated-rule (`dev/audit/config/bugclasses.json`).

**Failing test first**, `tests/features_model.py`: from one combi config, the two volumes add up to V, the two losses to the whole store's, and a space charge leaves the hot-water temperature unchanged. All three fail on main. **Mutation lines**: the share, both exponents, the cooling rate, the set-point cap, the `max(0, …)` in `dhw_feed_temp`. **Finder's harness**: `d12_layered`, all four starts, 48 h. **Null control**: option off, bit-equal plans, and its house of two ordinary tanks. **Goldens**: re-measured with `tests/env_drift.py`; combi scenarios will move and are claimed.

**Hot files**: `optimizer.py`, `thermal_model.py`, `dhw_planner.py`, `coordinator.py`. **After** R12-SEAM-solver-tank-credit, which rewrites much of `optimizer.py`: part 0 touches none of that, part 1 must be cut again on its merge. No single ref names that batch's head, so its merged diff is to be read before dispatch.

**Received**: the small direct-draw group carry (section 6) and `h8`, whose text I did not find in the roster; its owner must state it. **Owed out**: learning the share.

**To decide before the build:** (1) whether the five cells of section 5 are accepted for the warm rooms; (2) whether part 0 ships before R12-SEAM-solver-tank-credit; (3) whether 5 to 10 % over the hand-made set-up is accepted, or the minimum should be held at the probe.
