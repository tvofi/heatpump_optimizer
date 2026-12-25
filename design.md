# R12-OWNER-COMBI-LAYERED: a combi store is a hot-water tank on top of a buffer tank

Above the cap. No finder harness: owner report (#3225, #3398, #3529); the evidence is the acceptance harness `d12_layered` at `3cd943a77b`.
Read at `origin/main` `ab7f45c2ad`; the predecessor R12-SEAM-solver-tank-credit at `39aa1f3906` by diffstat only (see section 7). Paths without a folder are under `custom_components/heatpump_optimizer/`. The spike in this commit is the shape, not the build. Revision 2 answers four questions of tvofi, 25 December: sections 1, 2, 5 and 7 are corrected, 8 and 9 are new; its runs are under `proto/r2/`.

**In short**

- **A combi store is planned as the ordinary hot-water tank plus the ordinary buffer tank.** The one-node store and all its special code go. On layered stores the released option leaves rooms 35.1 K·h under the minimum, the split 0.1 (acceptance house, two starts, 24 h).
- **Setup asks one question with three answers**: layered (the default), tank in tank, no clear difference. All three use the same two tanks. The answer sets the picture, and whether the lower probe is used (section 8).
- **The old solver is not worth keeping for mixed stores.** It would save such a house about 6 % of its bill, for 401 lines.
- **For tvofi, before the build: a tank in tank may well layer.** In a plant with the inner tank as its own water, the store was 12 to 22 K warmer at the top. The plan proposed here held rooms and taps whether it layered or not, so a wrong answer does no harm there.
- **A house entered by hand as two tanks can choose "layered" and keep its plan bit for bit**; only the picture changes.
- **Correction to the first note**: its spike wrote the tap temperature to the pump, not the hotter tank temperature the plan needs. That must be fixed. It does not cure the five cells of section 5; they stay a question for tvofi.
- **Still not done: the row-by-row CSV proof** (section 4).

## 1. Owner and shape

One owner, the physical model, `thermal_model.py`; the rest only calls it. `tests/seam_map.json` has no row for this module.

| Where | New | Why there |
|---|---|---|
| stored config | `combi_store`: absent (two separate tanks), `layered`, `tank_in_tank` or `uniform` | replaces `dhw_combi_tank_enabled`; the picture needs the kind, so it is stored |
| `const.py` | `COMBI_UPPER_SHARE = 0.5` | used once, by the migration; section 3 says what it stands on |
| `__init__.py` | the entry migration splits a stored combi volume into `dhw_tank_volume` and `buffer_tank_volume`, once | from then on the stored volumes are the zones' own, so every reader is right without a combi branch |
| `thermal_model.py` | `coil_shares(eps, upper, lower)`, read in `from_config` | fields `dhw_effectiveness` (1.0) and `dhw_preheat_effectiveness` (0.0); an ordinary tank is the same law at 1 and 0 |
| `thermal_model.py` | `dhw_feed_temp(mains, lower)`; `dhw_tank_setpoint` | the set-point as a tank temperature. The charge limits and `dhw_step_target_c`, which the pump is sent, read it |
| `coordinator.py` | the resolved mains temperature goes through `dhw_feed_temp`; one-probe seeding in `tank_levels` | planned draws, ready energy and tap limits already read that one value |

The first note split the volume at every load. Storing the two volumes instead is what lets a hand-made house switch, and it removes two faults that note left open: `topology.py` and learned rates overwriting a zone's cooling rate, and `sensor.py` reading the configured volume (`proto/r2/stored_volumes.patch`; plans of the three old store types are bit-equal before and after the migration, on two climates).

With V the store plus its potable litres, f the share and eps the stored effectiveness (empty means 1):

- the migration writes f·V and (1-f)·V, both with the whole store's cooling rate, so the shell loss is counted once;
- upper coil `1-(1-eps)^f`, lower coil `1-(1-eps)^(1-f)`, with f from the two stored volumes: in series they give eps again;
- the tank set-point is what the coil needs for the user's number at the tap, at most the store's own maximum.

**Before**: the space plan and the hot-water plan exchange heat flux with one node for up to four rounds. **After**: the solver path of any house with two tanks.

**Invariants.** Option off: bit-identical (six solves, and one 24 h life equal in every figure). The two volumes add up to V. The migration runs once. A house that already plans its store as two tanks, as the live install does, keeps its settings and is never asked to change.

## 2. What the candidate does not cover by itself

| Case | Answer |
|---|---|
| **One probe** | It reads the zone it sits in. A lone probe, or two slots naming the same entity, is the upper zone; the lower zone carries on from the last plan, as any tank without a probe does today. One probe and two gave the same figures on the house's own pipes. |
| **Two probes** | Each seeds its own zone. Today the buffer probe wins and stands for the whole store. |
| **Pump mode label** | "Hot water" now means the upper zone only. Heat refused because the top was already hot falls from 38.6 to 10.0 kWh. A fallback in `pump_arbiter.py` ("top warm, so heat the rooms") is **not** added: on the split it removed the last 0.1 K·h and cost more (35.9 against 33.4, one start). |
| **Circuits that draw from the top** | Not modelled: the plan takes the rooms' heat from the lower zone. Not measured either; section 6. |
| **Pump without a diverter; a mixed store** | A charge lifts the whole store, the plan believes half. Planning again each hour corrects most of it; the rest is in sections 5 and 8. |
| **Wood or solar into the lower zone** | Ordinary external heat to the buffer. With 3 kW unplanned at midday: no missed hot water, 0.0 K·h cold against 3.9 today. |
| **Summer** | Nothing charges the lower zone, preheat falls towards zero, the upper zone does the work: 0.0 kWh missed against 0.71. |
| **Disinfection** | The cycle heats the upper zone. Potable water in the lower coil passes through it on every draw but is not itself heated. The litre limit and the force switch stay. |
| **Exchange between the zones** | Left out. The published overnight cooling (0.15 K/h) leaves about 5 W after the shell loss, near 0.2 W/K, assuming a 20 °C room. |

**Migration.** No question is asked. `tank_in_tank` stays that, every other old type becomes `layered`; effectiveness and potable litres keep their meaning. The refusal `combi_needs_store` goes: the split needs neither a throttling valve nor 100 L. **One refusal replaces it**: a store maximum below the hot-water set-point. A house whose buffer limit was 40 °C for its floor got no hot-water charge at all in the harness, silently.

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

**The split costs 5 to 10 % more than the hand-made two tanks**, which is why no such house is moved over. The option holds its minimum at the tap, the hand-made set-up at the probe.

**The set-point sent to the pump.** The first spike sent the tap number (50 °C) while the plan charged for a hotter tank, and the pump refused the rest. With the tank temperature sent, refused heat falls from 10.0 to 3.2 kWh in the 21 K house and is 1.1 kWh in the 10 K house. Rooms stay within 0.1 K·h and no tap falls short; money is 61.2 and 69.2, against 60.8 and 65.2 before. So the write is right for its own sake; it saves nothing.

**Second plant** (`proto/layered.py`, coil 0.85, planned every 6 h):

| Set | Runs | missed kWh, today / split | under min K·h, today / split |
|---|---|---|---|
| layered stores: 15 set-ups, plus shares 0.35 and 0.65 | 21 | 4.28 / 1.49 | 147.1 / 12.1 |
| D12 installs, every 35th of 514 | 15 | 12.5 / 5.2 of 156 | 80.5 / 64.6 |

**The five cells where the split misses more hot water**, planned hourly, second plant:

| Cell | missed, kWh: today / split / split with the tap number sent | rooms, K·h: today / split | Cause |
|---|---|---|---|
| install 105 | 0.00 / 0.04 / 0.50 | 30.1 / 18.3 | the pump stops at 60 °C |
| install 719 | 0.00 / 0.31 / 0.94 | 22.2 / 7.7 | the pump stops at 60 °C |
| install 837 | 0.00 / 0.10 / 0.75 | 23.6 / 15.3 | the pump stops at 60 °C |
| no diverter | 0.41 / 0.67 / 0.58 | 4.8 / 0.0 | the charge lifts the whole store |
| fully mixed | 0.08 / 0.21 / 0.57 | 0.0 / 0.0 | the charge lifts the whole store |

- **The three installs** (10.4 kWh of taps each) have a coil of 0.85 and a cold lower zone. To hold the minimum at the tap, the top must reach 61 to 63 °C, and that plant's pump stops at 60. The plan does not know this and expects a warmer top than it gets. Today's plan avoids it by keeping nearly all heat in the store while the rooms go cold.
- **The other two** (6.5 kWh): the plan expects the top 5 to 10 K warmer than it becomes, since half of the heat goes below.
- **Sending the right set-point cures none of the five.** The split column already assumes it. Sending the tap number, as the first spike did, makes four of them clearly worse; "no diverter" does not move by more than one start can tell.
- Not tried: telling the plan the pump's highest temperature, so that it would warm the lower zone instead. That is the first thing to try if tvofi does not accept the three installs.

**Solve time** rises on the 15 installs from 30.7 to 48.4 s in total, because the solver now weighs hot water against space as in any two-tank house. Machine load was not controlled. The one-number rule was not checked.

**Coverage.** One wood install had its wood tank modelled; my own two wood set-ups did not, and count for nothing. Not run: radiators, two probes across the installs, 48 h lives, starts 0 and 12.

## 6. The second requirement: hot water missed while the pump is idle

With the split, a group fed straight from the store takes heat from the lower zone and no longer competes for the top. In the cold two-zone house with a direct slab: 0.0 kWh missed, 0.0 K·h cold (today 7.9). That plant draws low. **A group piped to the top is not shown.** The acceptance needs that row before this requirement counts as met; if it fails, the group's draw belongs in the upper tank's balance, and that is a design question, not a fixer's.

## 7. Alternatives, parts and evidence

**Lost.** *Keep the node and correct the probe* (mean of two): rooms still 3.3 K·h cold on the second plant, and it needs two probes. *Two zones with exchange inside the solver*: keeps the flux rounds this group deletes, to carry about 5 W. *Whole coil to the upper zone*: one field less and 3.3 cheaper on the acceptance house, but at 0.85 it left 4.2 of 6.5 kWh of taps under 39 °C, against none with the series law. *Splitting at every load, the first note's shape*: a hand-made house could not switch with an equal plan, and two readers of the volumes and rates stayed wrong. *The old solver for mixed stores*, *one reading for both zones*: section 8. *An arbiter fallback alone as part 0*: 1.2 K·h and 40.3, against 33.4 for the split (one start).

| Part | Content |
|---|---|
| **0** | sections 1 and 8: the migration, the question in six languages, the one-probe seeding in `tank_levels`, the refusal. The old code is dead but present |
| **1** | the deletion. Counted on the spike with `ast`: 21 functions and methods, 4 constants, 6 fields removed; 4 functions, 1 constant, 2 fields added; 401 lines fewer, 315 of them code. `archscore`: dS +0.0006, admissible, no metric rises. The stored-volumes change is not in this count |
| **2** | the picture, section 9; after part 0, independent of part 1 |

**The spike leaves open, for the fixer**: the hot-water learner now runs on combi stores; texts for `dhw_split`, `combi_needs_store` and "drawn from the buffer store" are orphaned; `dhw_source` still says `combi`; the help text that sends "two tanks in one shell" to the two-tank set-up must now name "layered". Class checks: P2 and N-duplicated-rule (`dev/audit/config/bugclasses.json`).

**Failing test first**, `tests/features_model.py`: from one combi config, the two volumes add up to V, the two losses to the whole store's, and a space charge leaves the hot-water temperature unchanged. All three fail on main. In part 0 also: a hand-made house with and without `combi_store` gives equal parameters, and `dhw_step_target_c` gives the tank temperature. **Mutation lines**: the share, both exponents, the cooling rate, the set-point cap and its conversion, the seeding condition, the `max(0, …)` in `dhw_feed_temp`. **Finder's harness**: `d12_layered`, all four starts, 48 h. **Null control**: option off, bit-equal plans, and its house of two ordinary tanks. **Goldens**: re-measured with `tests/env_drift.py`; combi scenarios will move and are claimed.

**Hot files**: `optimizer.py`, `thermal_model.py`, `dhw_planner.py`, `coordinator.py`. **After** R12-SEAM-solver-tank-credit, which rewrites much of `optimizer.py`: part 0 touches none of that, part 1 must be cut again on its merge. No single ref names that batch's head, so its merged diff is to be read before dispatch.

**Received**: the small direct-draw group carry (section 6) and `h8`, whose text I did not find in the roster; its owner must state it. **Owed out**: learning the share.

## 8. The question in setup

**Market.** No product was found that is sold as mixed; combi stores are built to layer. Loss of layering is blamed on a large pump flow and on the pipework. One consumer portal (energie-experten.org, no measurements) calls the classic tank in tank poor with heat pumps because all heating water must be brought to hot-water temperature. So setup asks how the tank behaves, and nothing is detected by a threshold.

Shown only when hot water and heating share one tank. Label: **"Is the water at the top of the tank clearly warmer than at the bottom?"**

| Stored | Answer shown | Plan | Picture |
|---|---|---|---|
| `layered`, default | Yes, hot water on top and heating water below | two tanks, each probe for its own zone | one tank, two zones |
| `tank_in_tank` | It is a tank in tank: a smaller hot-water tank inside the larger one | two tanks, **one-probe rule** | inner tank inside the outer one |
| `uniform` | No clear difference | two tanks, **one-probe rule** | one tank, one temperature |

- The one-probe rule is not new: the hot-water probe sets the upper zone and the lower zone follows the last plan (section 2). "Tank in tank" and "no clear difference" only add themselves to its condition. With one probe all three answers plan the same.
- The old question "How the tank makes hot water" loses its tank-in-tank answer. Its effectiveness may stay empty, meaning "my set-point is what the top sensor reads", which is the two-tank behaviour.
- The form asks for two volumes; the help says "half each if you do not know". Nothing is guessed from sensor history (on hold, tvofi 25 December).
- All texts in six languages: `proto/r2/texts.md`. The Danish, Finnish, German, Norwegian and Swedish ones need a native reader.

**What a mixed store gets.** Acceptance house, fully mixed, starts at 6 and 18 h; second plant, one 24 h life:

| Plan | even | short, kWh | second plant: missed of 6.5 kWh |
|---|---|---|---|
| combi option today (old solver) | 92.8 | 0.70 | 0.08 |
| two tanks, one-probe rule (**chosen**) | 98.4 | 0.78 | 0.21 |
| two tanks, the one reading given to both zones | 95.2 | 0.81 | **1.09** |

The third row looks natural for one temperature and is cheaper in one house, but in the other it leaves a sixth of the hot water missing: the plan sees a warm lower zone, charges only the upper one, and the heat spreads. **Keeping the old solver** would give the mixed house about 6 % of its bill and 0.1 kWh of hot water a day. Its price is the 21 functions, 4 constants, 6 fields and 401 lines of part 1, plus two solver paths to test for every combi change; `archscore` barely sees it (0.0006). Not recommended, since no store sold as mixed was found.

**Tank in tank: tvofi's assumption, not measured.** I built the plant the question asks for: 150 L in its own vessel over the store's full height, heated only through its wall (0.5 kW/K, my estimate), in 461 L. One start, 24 h, one probe:

| Pipes | outer water, top over bottom (median) | rooms under min, K·h: today / chosen | tap short, kWh |
|---|---|---|---|
| two pairs, hot water returns higher | 22 K | 34.1 / 0.1 | 0 |
| one pair, all charges return at the bottom | 12 K | 9.7 / 0.0 | 0 |
| two pairs, water stirred each minute | 0 K | not run / 0.0 | 0.26 |

A coil store with one pair of pipes behaved like the inner tank (12 K). In this plant the pipes and the flow decide, not the inner tank. The plant does not model the stirring a strong pump causes, so it does not disprove the assumption. **What settles it**: a day of top and bottom readings from a real tank in tank. The chosen plan held rooms and taps in all three rows, so a wrong answer costs money at most; giving both zones the one reading left rooms 6.2 K·h cold in the first row.

**Existing users.** Release line: *"Combi tanks are now planned as hot water on top and heating water below, so rooms no longer go cold while the tank keeps its hot water. Your settings are carried over. If your tank has no clear difference between top and bottom, say so under Heating system and heat storage. If you entered a combi tank as two tanks, nothing changes; choose 'layered' there to see it drawn as one tank."*

| House entered by hand (380 L + 125 L), then answered | 24 h plan, mild and cold winter day |
|---|---|
| layered | bit-equal: heating, hot water, both temperatures |
| tank in tank, no clear difference | bit-equal from equal start temperatures; with two probes the lower one is no longer read |

## 9. The process view

![Today and mock-ups](proto/r2/pictures/sheet.png)

**Today** a combi store is drawn as two vessels, one of them a small "hot water" tank fed from the buffer. **After**: one vessel. The mock-ups are drawn on the released card's own symbols and are not the build. Single pictures are beside the sheet.

- **Data**: `describe_setup` and `process_plant.py` pass `combi_store` on. The parts and pipes are those of a two-tank house (`diverter`, `buffer_tank`, `dhw_tank`), so flows, valve states and temperatures need no new rule; the special edge from buffer to hot-water tank goes.
- **Card**: when `combi_store` is set, `dhw_tank` is placed on top of `buffer_tank` in one outline, sized by the sum of the litres. Layered: a border between the zones, each zone's temperature at its probe, one coil through both. Tank in tank: an inner vessel instead of the coil. No clear difference: one tint and one temperature, that of the hot-water probe.
- **Pipes**: the pump's hot-water charge enters the upper zone and returns at the border. Heating, the wood boiler and the circuits join the lower zone.
- **Where it ships**: as its own part. The redraw is already released (#4867 merged its third part); I found no text for a "P17" in the tree, so whether it takes this on is for the orchestrator to place.
- **Tests**: rows M04, M11 and M23 of `tests/card_browser.mjs` cover combi stores and change; add one row for each kind and one with wood.

## 10. To decide

1. Whether the five cells of section 5 are accepted for the warmer rooms.
2. Whether "tank in tank" ships on the unmeasured assumption. The plan is safe either way; the picture would show one temperature for a store that may have two.
3. Whether the mixed house's 6 % is accepted for the simpler code.
4. Whether part 0 ships before R12-SEAM-solver-tank-credit.
5. Whether 5 to 10 % over the hand-made set-up is accepted for migrated stores, or their minimum should be held at the probe.
