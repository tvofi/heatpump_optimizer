# R12-OWNER-COMBI-LAYERED: a combi store is a hot-water tank on top of a buffer tank

Above the cap. No finder harness: owner report (#3225, #3398, #3529). Revision 3, on the verdict at `8c37e18148` and the orchestrator's rulings on it.
Read at `origin/main` `659aa761a9` (its code equals `ab7f45c2ad`). Paths without a folder are under `custom_components/heatpump_optimizer/`. The spike in this commit is the shape, not the build. Runs and harnesses of this revision: `proto/r3/`. Every figure of revisions 1 and 2 from the acceptance houses is void: their harness did not give the program the houses' own start price and least running minutes.

**In short**

- **A combi store is planned as the ordinary hot-water tank plus the ordinary buffer tank.** The one-node store and its special code go. On the two clearly layered acceptance stores the released option leaves rooms 141 and 145 K·h under the minimum (four starts, 36 h each); the split leaves 0.0 and 1.4, for 3 % more than two tanks entered by hand.
- **The whole coil counts for the upper zone.** Nothing is booked as preheat until it is learned or measured. Counting on it, as revision 2 did, costs 10 to 15 % more and gives no more hot water, whatever share the lower part really has.
- **One number says where a hot-water charge goes**: the share that warms the lower zone. 0 on a layered store, 0.7 on one without a clear difference. With it a fully mixed store misses about as much hot water as today, for a slightly lower bill: 0.78 against 0.70 of 13.3 kWh in the acceptance house, all of it in the first 12 hours, and 0.11 against 0.44 of 6.5 kWh in the second plant.
- **The set-point the pump gets is the user's own**, raised only where the tap minimum needs it, and never over the store's or the pump's limit.
- **The migration touches only stores the program plans as combi stores today**: 194 of the 514 combi installs of the D12 set. The other 320 keep their plans.
- **Four acceptance cells stay slightly worse than today**, each named in section 5. **Still not done:** pictures in dark and mobile (N3).

## 1. Owner and shape

One owner, the physical model, `thermal_model.py`; the rest only calls it. `tests/seam_map.json` has no row for this module.

| Where | New | Why there |
|---|---|---|
| stored config | `combi_store`: absent (two separate tanks), `layered`, `tank_in_tank` or `uniform` | replaces `dhw_combi_tank_enabled`; picture and probe rule need the kind |
| stored config | `combi_charge_below`, absent means 0 | the one number of a charge; the setup answer writes it |
| `const.py` | `COMBI_UPPER_SHARE = 0.5`, `COMBI_TAP_MARGIN_K = 4.0`, and 0.7 for `uniform` | the first is used once, by the migration |
| `__init__.py` | the entry migration splits a stored combi volume into `dhw_tank_volume` and `buffer_tank_volume`, once | every reader is then right without a combi branch |
| `thermal_model.py` | fields `dhw_effectiveness` (1.0), `dhw_charge_below` (0.0), `one_store` (off); `dhw_tank_setpoint`; `charge_below_kw` | an ordinary tank is the same law at the values in brackets |
| `optimizer.py` | the hot-water plan reaches the space solve with the heat its charges leave below | it already reached it with its power; no rounds between the two solves |
| `coordinator.py` | one-probe seeding in `tank_levels` | as in revision 2 |
| `flow_lift.py` | the pump's outlet offset on a hot-water charge is the store's (5 K), not a coil's (10 K), when `one_store` is set | the pump heats the store's own water. Without it a store behind a 55 °C pump could not reach its minimum |

- **Coil.** The upper zone has the stored effectiveness, the lower one none. `coil_shares`, `dhw_feed_temp` and the preheat field of revision 2 are gone, and with them the frozen preheat (verdict point 2).
- **The lower zone's own share** is a stored quantity of its own, `combi_coil_below`. Absent means 0. This build neither reads nor offers it, because no code can fill it yet and an unused field is dead code. Section 3 finds no gain in learning it. A group that does so all the same adds the key together with its law, `1-(1-eps)/(1-below)` for the upper zone, and lets the preheat follow the planned lower temperature.
- **A charge** of heat Q puts (1-s)·Q in the upper zone and s·Q in the lower one. Three functions carry it: `dhw_heat_kw`, its per-COP form and its inverse.
- **Tank set-point** = max(the user's set-point, what the tap minimum plus 4 K needs behind the coil), at most `buffer_max_temp` and `pump_max_outlet_c`. An ordinary tank (effectiveness 1) keeps the user's number untouched.
- **Store status.** `buffer_is_store` adds the hot-water litres when `one_store` is set, so it judges the physical tank. Rows 936 and 973 of D12 (130 L) stay stores.

**Before**: the space plan and the hot-water plan exchange heat flux with one node for up to four rounds. **After**: the solver path of any house with two tanks.

**Invariants.** Option off: 677 of 677 rows of `other.json` give a byte-identical plan. The two volumes add up to the store plus its potable litres. The migration runs once.

## 2. The migration

It asks the model: only where today's `combi_tank_active` holds (hot water on, throttling valve, 100 L, no wood coil) does it write the two volumes, both with the whole store's cooling rate. Elsewhere it only drops the flag, which had no effect there, and the house keeps the separate tank it is planned with.

| D12 combi installs | today | after |
|---|---|---|
| 194 active | one node | `layered`, or `tank_in_tank` where that was the type |
| 320 not active | separate 300 L tank | the same tank, and 335 of 335 such rows give a byte-identical plan (15 of them from the day-feature set) |

- **An older release after a downgrade** (N5): the major version is unchanged, so it loads. It finds no combi flag and plans the two volumes as two separate tanks. That is the set-up a user would enter by hand; the picture shows two vessels.
- **The refusal** `combi_needs_store` goes. One replaces it: a store maximum below the hot-water set-point.
- **Two slots naming one entity** count as one probe only when `combi_store` is set (N4). For any other house nothing changes.
- **The hot-water learner stays off** on these stores, as today (N6): its guard reads `one_store` instead of `combi_tank_active`.

## 3. The coil: what the preheat row says

Family taps, 45 °C set, 40 °C at the tap, coil 0.85, 36 h, starts 6 and 18. The plant's coil gives the stated share of a draw from below; it shares no formula with the plan.

| Plant's share from below | plan's share 0 | by the volumes | the plant's own share | today |
|---|---|---|---|---|
| 6 % | **98.5**, short 2.72 | 111.0, short 2.92 | 100.0, short 2.70 | 84.4, short 3.10, rooms 56 K·h cold |
| 20 % | **94.5**, short 3.49 | 107.9, short 3.64 | 101.2, short 3.63 | 86.5, short 3.92, rooms 49 K·h cold |
| 41 % | **91.9**, short 5.74 | 100.8, short 6.24 | 102.0, short 6.42 | 85.3, short 6.33, rooms 66 K·h cold |

The first number is `even`, the bill with the end heat priced; `short` is hot water missed, of 20.9 kWh. Moved prices shift `even` by at most 0.8 in the arms so tested. The withdrawn box is repeated on its corrected harness, `probe/job-d12-preheat-own-settings` at `b4a8eafc5e`, unchanged, in this seat's own container (48 h, 48 of 48 lives, `proto/r3/preheat/`): on all six rows, light and family taps, preheat by the volumes is 10 to 15 % dearer and misses more hot water. The orchestrator's own box for it had not reported at this handoff. "By the volumes" is revision 2. "The plant's own share" is what a perfect learner would give: never better than 0, and 2 to 11 % dearer. So learning the share is not worth a group on this evidence.

## 4. The set-point and the charge share

Second plant (`proto/r3/layered.py`: two zones, coil share 0.11 below, planned hourly, 24 h; hot water missed of 6.5 kWh). It states no start price, so the harness fault does not touch it.

| Written to the pump, 45 °C asked | layered | layered, 340 L | layered, 130 L | station |
|---|---|---|---|---|
| today, 45 °C | 0.19 | 0.28 | 0.60 | 0.76 |
| two zones, 45 °C | 0.23 | 0.37 | 0.73 | 0.75 |
| two zones, minimum + 4 K (50 °C; station 55 °C) | **0.01** | **0.00** | **0.07** | **0.00** |

The 4 K is what a plan step and the pump's own restart take from the top before new heat arrives; without it every layered row lost a little against today. On installs that ask for 55 °C the write goes to 55.9 °C, and to 60 °C where the coil is a station's 0.75, against 70 °C in revision 2.

**Charge share**, same plant, set-point as above:

| Store | today | share 0 | share 0.5 (the lower volume's) | share 0.7 |
|---|---|---|---|---|
| fully mixed | 0.44 | 1.21 | 0.31 | **0.11** |
| every charge starts at the bottom ("no diverter") | 0.12 | 0.92 | 0.47 | **0.14** |
| layered | 0.19 | 0.01 | 0.00 | 0.00 |

One number cures both cells. It is 0.7 and not the lower volume's half, because the lower zone is the colder one and takes the charge first.

## 5. Closed loop

**Acceptance houses**, harness of `probe/job-layered-text-e404079a` with the houses' own settings, 36 h, planned hourly. Rows marked * are its published ones. `short` is hot water missed.

| Store (starts) | today: even, rooms, short | two tanks by hand | two zones, right answer |
|---|---|---|---|
| layered, 21 K (4) | 164.5*, 144.5, 0.00 | 157.5*, 2.4, 0.00 | 162.6, 1.4, 0.00 |
| layered, 10 K (4) | 203.3*, 141.2, 0.00 | 175.9*, 0.5, 0.00 | 180.3, 0.0, 0.00 |
| about 6 K (4) | 282.7*, 0.0, **0.00** | 250.9*, 0.0, 0.29 | layered: 254.9, 0.0, 0.32; no clear difference: 277.7, 0.0, 0.17 |
| fully mixed (4) | 269.1*, 0.0, 0.70 | 256.9*, 0.0, 0.81 | no clear difference: 262.2, 0.0, 0.78 |
| fully mixed, family taps (2) | 147.0, 0.0, 4.24 | not run | no clear difference: 145.9, 0.0, 4.20 |
| one pipe pair (2) | 121.6, 11.5, 0.00 | not run | layered: 102.5, 0.0, 0.00 |
| one pipe pair, family taps (2) | 141.4, 0.3, 3.31 | not run | layered: 122.7, 0.0, 3.12 |
| fresh-water station (2) | 83.8, 92.1, 0.19 | not run | layered: 97.9, 0.1, 0.17 |
| tank in tank, two pipe pairs (1) | 47.0, 69.6, 0.00 | not run | 49.9, 0.2, 0.00 |
| tank in tank, one pipe pair (1) | 69.7, 14.2, 0.00 | not run | 55.9, 0.0, 0.00 |
| tank in tank, water stirred (2) | 135.5, 0.0, 0.60 | not run | **141.5, 0.0, 0.70**; with "no clear difference" 126.5, 0.0, 0.67 |
| rooms piped to the top (2) | 132.8, 0.0, 0.04 | 122.4, 0.0, 0.06 | 128.5, 0.0, 0.05 |
| the same, family taps (2) | 135.9, 0.0, 3.82 | 129.3, 0.0, 3.39 | **141.5**, 0.0, 3.55 |

Rooms are K·h under the minimum, summed over the starts. The harness reproduces the published fully mixed row at start 6 to the last figure. Where a price stands beside cold rooms, the two bills are not comparable.

**Cells that are worse than today**, all named:

- *About 6 K*: 0.32 of 13.3 kWh hot water missed against none, for 10 % less money. Two tanks by hand miss 0.29.
- *Fully mixed*: 0.78 against 0.70 of 13.3 kWh. In both plans all of it falls in the first 12 hours, which still carry the start temperatures; after that neither misses any.
- *Tank in tank with stirred water*: 4 % dearer and 0.10 of 6.6 kWh. "No clear difference" removes the extra cost.
- *Rooms piped to the top, family taps*: 4 % dearer, with less hot water missed.

**Second plant, 24 h, one probe.** Hot water missed in kWh and rooms under the minimum in K·h, today / two zones:

| Set-up | hot water | rooms | Set-up | hot water | rooms |
|---|---|---|---|---|---|
| modulating pump | 0.19 / 0.01 | 16.9 / 0.3 | on/off pump (3.0 to 3.5 kW) | 0.19 / 0.01 | 16.4 / 0.3 |
| radiators | 0.17 / 0.00 | 5.6 / 0.4 | cold week | 0.18 / 0.00 | 3.6 / 0.7 |
| two floors | 0.21 / 0.01 | 19.4 / 0.0 | direct slab | 0.19 / 0.01 | 5.0 / 0.0 |
| 930 L | 0.15 / 0.01 | 16.9 / 0.3 | 340 L | 0.28 / 0.00 | 2.6 / 0.2 |
| 200 L | 0.42 / 0.01 | 0.6 / 0.2 | 130 L | 0.60 / 0.07 | 0.3 / 0.2 |
| station | 0.76 / 0.00 | 16.1 / 0.3 | tank in tank | 0.00 / 0.00 | 16.4 / 0.3 |
| pump limit 55 °C | 0.19 / 0.01 | 14.7 / 0.3 | 3 kW of sun at noon | 0.19 / 0.01 | 12.5 / 0.0 |
| April | 0.20 / 0.01 | 0.0 / 0.0 | summer | 0.25 / 0.00 | 0.0 / 0.0 |
| true share above 0.35 | 0.24 / 0.02 | 12.8 / 0.2 | true share above 0.65 | 0.16 / 0.00 | 14.3 / 0.2 |

Installs 105, 719 and 837, the three refused by revision 2's set-point, miss 0.00 of 10.4 kWh in both plans, and their rooms are 27, 19 and 21 K·h cold today against 15, 7 and 13. Two probes and one gave equal hot water in the set-ups run with both.

## 6. Every combi row of D12

`d12_no_worse` with `combi.json` (580 rows, four price variants), main `659aa761a9` against the spike, one table row per install in `proto/r3/compare.txt`.

| Set | Judged on | Result |
|---|---|---|
| 335 rows the migration leaves alone | byte for byte | 335 identical |
| 677 rows without a combi store (`other.json`) | byte for byte | 677 identical |
| 245 rows planned as combi stores | main's model, and the spike's | number and bill better in 245 of 245, on both; no row colder; none hotter than its limit |

**One count is worse in all 245, and it is the ruler's.** `compare.py` replays the spike's plan on main's single mixed node, where the lower zone cools the taps, and reads "hot water shorter". So hot water is read again, each plan on its own tree's model (`proto/r3/water.py`), in K·h of the tank under a line:

| Line | 192 installs | 53 rows with a pump limit |
|---|---|---|
| the hot-water requirement | 17,063 → 25; most any row gains 0.11 | 361 → 40; 4 rows worse, by at most 4.2 |
| 40 °C at the tap | 42,146 → 0 | 2,840 → 7; no row worse |

Most of the 53 are the synthetic table houses. The four worse ones keep 40 °C at every tap. An ordinary pair of tanks with the same limit falls short there too (houses 21 and 27: 3.9 and 6.7 K·h, against 3.5 and 5.0 here).

**Closed loop on the installs**: every fifth of the 194, 38 rows, second plant, planned every two hours. Hot water missed 0.0 in both. Rooms 239 → 139 K·h cold, no row colder. Net money lower in sum; three rows dearer by up to 1.2, all with warmer rooms.

**Solve time** on the 245 rows rises from 789 to 1,362 s, because hot water and space are now weighed as in any two-tank house. Machine load was not controlled.

## 7. The combination matrix

"D12" is the per-row set of section 6; "house" and "plant" are the closed loops of section 5. The fixer turns each line into a check on `from_config` and the migration.

| Axis | Values and where they are covered |
|---|---|
| Store answer | layered, tank in tank, no clear difference: house, plant. Old types, all four: D12, 48 active installs each |
| Exchanger | coil, inner tank, station: house, plant. Wood coil: not a combi store today, stays as it is (D12, null) |
| Layout and valve | no valve layout, one tank with valve, 4-way, upper floor with direct slab: D12, 48 or 49 active each, and 7 to 10 each in closed loop. No throttling valve: stays as it is (null) |
| Zones and emitters | one and two zones: D12, 97 each. Floor: house. Radiators, direct slab: plant. Rooms piped to the top: house |
| Second heat | wood boiler with its own tank: D12, 97 active; 3 kW of sun into the store: plant |
| Diverter | two pipe pairs, one pair: house. Charge from the bottom: plant |
| Probes | one and two: house, plant. None: both zones follow the last plan, as any tank does today; **owed** as a unit check |
| Pump | on/off and modulating: plant. Limit 55 °C: plant, D12 |
| Set-point entity | none, or on its own step: `dhw_step_target_c` bounds the write as today; **owed** as a unit check |
| Store size | 130, 200, 340, 600, 930 L: plant |
| Cooling | no row in either set. The lower zone is an ordinary buffer there, so the branch is the ordinary one; **owed** as a check that a combi store with cooling plans as its two tanks do |

## 8. The setup question

Shown only when hot water and heating share one tank. Label: **"Is the water at the top of the tank clearly warmer than at the bottom?"**

| Stored | Answer shown | Charge share | Lower probe | Picture |
|---|---|---|---|---|
| `layered`, default | Yes, hot water on top and heating water below | 0 | read | one tank, two zones |
| `tank_in_tank` | It is a tank in tank: a smaller hot-water tank inside the larger one | 0 | not read | inner tank inside the outer one |
| `uniform` | No clear difference | 0.7 | not read | one tank, one temperature |

The type list keeps "fresh-water station" beside the coil: it only fills in the effectiveness (0.75) and the potable litres (0). Texts in six languages: `proto/r2/texts.md`, unchanged.

**When the answer is wrong**

| Store | Answer | Hot water missed, second plant | Against today |
|---|---|---|---|
| fully mixed | layered, one probe | 1.21 of 6.5 kWh | 0.44 |
| fully mixed | layered, two probes | 1.41 | 0.44 |
| every charge starts at the bottom | layered | 0.92 | 0.12 |
| layered | no clear difference | 0.00, bill 6 % higher on the 21 K house | 0.19 |

So "layered" given on a mixed store is the one answer that costs hot water. In the height-resolved plant the same wrong answer costs far less: 0.83 against 0.70 of 13.3 kWh, and 1 % more money. A one-pair store is right as "layered" there. The two plants disagree on how bad it is, not on the direction.

**Existing users.** Release line: *"Combi tanks are now planned as hot water on top and heating water below, so rooms no longer go cold while the tank keeps its hot water. Your settings are carried over. If your tank has no clear difference between top and bottom, say so under Heating system and heat storage. If you entered a combi tank as two tanks, nothing changes; choose 'layered' there to see it drawn as one tank."*

A hand-made two-tank house that then says "layered" keeps its plan bit for bit while its effectiveness is empty (`proto/r2/equal.py`).

## 9. The store's bottom, the 4-way valve and the emitter design

The lower zone is the ordinary buffer tank. Every layout therefore reads it as it reads a buffer today: the pump's heating outlet is that tank plus the learned offset, the mixing valve, the 4-way valve and a direct slab draw from it, and heating water returns to it. Neither the top nor a mean of the two is read. This holds for all four layouts.

**For R12-OWNER-EMITTER-CONDUCTANCE** (`b6f41676`): its stay "Combi store" reads "the combi switch", which this group deletes. The key is `ThermalParameters.one_store`, set by a stored `combi_store`. While its stay is on, nothing is learned there. If it is lifted, hot-water draws leave the lower zone alone at coil share 0, and a charge moves it by its share `combi_charge_below`.

## 10. The process view

Unchanged from revision 2: one vessel instead of two, `dhw_tank` on top of `buffer_tank` in one outline, the special edge from buffer to hot water removed. Mock-ups: `proto/r2/pictures/sheet.png`. The card needs only `combi_store` in `describe_setup` and `process_plant.py`. Before the picture part ships: each kind with and without wood, light and dark, desktop and mobile (N3). Rows M04, M11 and M23 of `tests/card_browser.mjs` change.

## 11. Parts, tests and what goes

| Part | Content |
|---|---|
| **0** | sections 1, 2 and 8: migration, question, probe seeding, refusal, charge share, set-point |
| **1** | the deletion: 21 functions, 4 constants and 13 fields removed against 5 functions, 2 constants and 3 fields added; 388 lines fewer net. `archscore`: dS +0.0006, IMPROVES, no metric rises |
| **2** | the picture; after part 0, independent of part 1 |

**After batch D2** (R12-SEAM-solver-tank-credit), whose merged diff is read before dispatch. D2 gets no further combi rules. Part 1 also deletes what D2 adds for the one node, by name at `ded178cfbf`: `combi_store_limited`, `combi_store_piped_through`, `_combi_effectiveness`, `_space_net_kw`, `_hot_store_draw`, `_cycle_flux`, and the combi branches of `pump_heat_stop_c` and `buffer_store_max_c`.

**Failing test first**, `tests/features_model.py`, all red on main: from one active combi config the two volumes add up to the store and a space charge leaves the hot-water temperature unchanged. Also in part 0:

- a combi config without a throttling valve migrates to an equal `ThermalParameters`;
- a 130 L store is a store before and after;
- a charge with share s raises the two zones by (1-s)·Q and s·Q, in the walk and in the space solve alike;
- the set-point stops at `pump_max_outlet_c`, and at effectiveness 1 it is the user's number;
- the station gets 0.75 above and nothing below.

**Mutation lines**: the migration's predicate, the effectiveness it writes out for a store that never set one (0.85), the outlet offset, both volumes, the cooling rate, the share in each of its three functions and in the heat below, the margin, both caps, the seeding condition, the litres in `buffer_is_store`. **Null control**: option off, bit-equal plans. **Goldens**: combi scenarios move and are claimed.

**For the fixer to solve**: the spike books the heat below as external heat. With a wood tank modelled that heat would land in the wood tank, so the build needs its own path to the buffer; no row has share 0.7 on a house with a wood tank feeding the buffer that proves it. The three 4-way installs run with share 0.7 used the spike's wrong path. `topology.py`, `assistant.py` and the form still read the old switch.

**Lost.** *Preheat by the volumes*: section 3. *A charge share taken from the volumes*: section 4. *The user's set-point turned into a tap temperature*: 62.9 °C instead of 55.9 °C on installs that ask for 55 °C, where no tap of the 38 sampled ones falls short at 55.9 °C. *The old solver for mixed stores*: 388 lines more, for nothing measured once the share is there.

## 12. The verdict, point by point

| Point | Answer |
|---|---|
| 1 coil law | taken: section 3; written set-point per row in `proto/r3/setpoints.txt` |
| 2 frozen preheat | gone with the law; owed by the group that learns the share |
| 3 migration | the model's own predicate: section 2 |
| 4 small stores | judged on the physical tank: section 1; rows at 130 and 200 L in section 5 |
| 5 station | 0.75 above, 0 below, own rows in sections 4 and 5; its cold return reaches the plan through the lower probe |
| 6 worse cells | section 5: installs 105, 719 and 837 are cured; so are both cells of the second plant once the answer is "no clear difference" (0.14 against 0.12, 0.11 against 0.44). With the modulating pump the first reads 0.24 against 0.12; per-row table in section 6 |
| 7 matrix | section 7 |
| 8 4-way valve, sibling | section 9 |
| N1 863 rows | played already, by the orchestrator's ruling, and not repeated here. This seat did not find that table on origin and quotes no figure from it |
| N2 group piped to the top | run: no more hot water missed than today beyond 0.01 kWh; up to 4 % dearer (section 5) |
| N3 pictures | owed by part 2 |
| N4, N5, N6 | section 2 |

## 13. To decide

1. **A mixed store whose owner does not answer after the update.** It becomes "layered" and may miss more hot water (1.2 against 0.4 of 6.5 kWh in one plant, 0.8 against 0.7 of 13.3 in the other). The other default, share 0.7 until answered, protects it and costs a layered store about 6 % and some room warmth (one install 21.8 against 20.9 K·h today). I recommend "layered": no store sold as mixed was found.
2. **Tank in tank.** If tvofi's assumption holds and such tanks do not layer, their share should be 0.7: 126.5 against 141.5. If they layer, 0 is right. A day of top and bottom readings from one real tank settles it. Until then 0.
3. **About 3 % over the hand-made two tanks** on layered stores, for a top that is about half a kelvin hotter and split in half.
