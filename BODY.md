Fourteen faults in how optional sensors are read, and the rules that let them in.

**When a sensor matters.** A house without hot water was told its tank sensor was missing, and one on Tibber that its old price sensor had a strange unit. `slot_use.SLOT_IN_USE` now says, per slot, when anything stands on it; the problem record, the price-unit notices and the export price ask it, and the saved scenario's price history no longer takes hours from a price entity the home has left. A slot not in use still delivers its reading, so a wrong row can hide a notice and never a sensor (#5094, #5095). The two compressor frequency slots answer each for its own entity (#5096).

**How old a reading may be.** A house meter whose every report differs could not be told from one that reports only on change, and had no age limit: one dead at 6.4 kW was planned as 6.4 kW for ever. It is now refused after a day at one figure, or twice the longest stand it has shown, once it has been heard for a day. Time at nothing or at a standby draw counts for neither, and a figure of ten of the meter's own steps or fewer is not judged: a meter in whole kilowatts shows an empty house as 1 kW for a week. Only the house meter is judged so: what one machine shows it may hold for as long as it runs steadily, so a dead pump, flow, COP or frequency sensor still has no limit, as on main. A lost valve target hands the plan back the configured one (#5140). Where none was typed the last one read stands for six hours, because an empty figure means the comfort ceiling to the plan. Every entity is read by one reader that takes the caller's clock and has none of its own (#5469).

**What a reading may be.** A reading of the panels' production or forecast over 150 kW and a flow temperature under 0 °C are no readings (#5267, #5275); the solar radiation meter still has no upper limit, as on main. One forecast row over that says the unit of the whole list is wrong, so none of it counts and the panels' page refuses it. A heat meter that does not see hot water gives no heat in a hot-water run, and such a run still counts as nothing put into the store (#5106). The rating given for a stove bounds the heat planned from it (#5165).

**What the plan makes of it.** A zone without a thermometer of its own is read by its rooms, so a room at its target asks for no lift (#5279); the plan starts from those that read, and the learners take the zone only while all of them do. The slab gets one verdict per cycle, on that cycle's mode (#5315). A cycle whose closing read fails keeps the mean of what was metered, if that is half of it or more; a meter that fell silent, with no change to say when, counts as metered up to its last change (#5091). Both room sources go through one reader and are tested alike (#5364). One `clamp` in `const.py` gives the low end for a number that is none (#5404); it replaces the hand-written ones in the files this change touches, the others stay.

Beyond the findings: a house of zones whose thermometers read a cycle late after a start put every zone at the built-in 21 °C and left the later ones there; no zone has a temperature now until something reads. A lost hot water sensor leaves no reading behind, and the humidity past the forecast's end is none.

Not chosen: answering "not configured" for a slot not in use, because five of them still feed a value that is shown; an age limit for every meter, tried first and refused in review: a frequency sensor and a pump meter that lived were called dead after three hours of a steady run; and two verdicts on the slab kept in step, because the second has no other job.

Closes #5091
Closes #5094
Closes #5095
Closes #5096
Closes #5106
Closes #5140
Closes #5165
Closes #5267
Closes #5275
Closes #5279
Closes #5315
Closes #5364
Closes #5404
Closes #5469

The class issues: #3748 loses two more ways in here (the valve target, and the humidity past the forecast's end) and its house meter; #4755 gets its check, a published sensor slot with neither a row in the table nor a place on the list of those that always count is refused. All members of #4740 and #4772 are closed, each with its check in the tree (`tests/entities.py`, `tests/features_inputs.py`), and #3762's check was refused by its own root-cause note. None is closed by this pull request.

## Head

b53e86ae5ad57612961dc87b9ffd633e2525202d

## Mutation proof

Nine of the fixes taken out by hand, all at once (the slot table answers yes to all, the silence limit, the metered share, the run a meter does not see, the lower supply bound, the zone's rooms, the stove's rating, the configured valve target and the clamp's order), under the head's `tests/features_inputs.py`:

```
  FAIL a switched-off feature's dead sensors are no problem: only the speed sensor, read whatever is on
  FAIL on each supported setup lost inputs are named and hold no value, live ones are read, and with none configured nothing is said; a cold-water sensor in a house without hot water is not named
  FAIL a cycle whose closing read alone fails keeps the mean of what was metered (D1-s2-02); one with no reading has none
  FAIL every row both ways: in use, a missing, dead or unreadable sensor is a problem; not in use it is none (D12-s2-72)
  FAIL a price unit is named for the slot something reads and no other, and the export entity prices only a house with panels (D12-s2-71)
  FAIL each frequency slot answers for its own entity: a lost number is not hidden by the sensor, a lost sensor not blamed on the number (D12-s2-73)
  FAIL a house meter dead at 6.4 kW is believed for a day and not longer, however often it is read, nor longer for the nights it stood at 0
  FAIL it is then named, and its limit is a day
  FAIL one that has stood at a running figure for longer than half a day is given twice that stand
  FAIL null: what stands at nothing, or at a standby draw up to the running threshold, is never refused for its age
  FAIL null: an empty house on a meter in whole kilowatts, or at ten of its steps, is not taken for a dead meter; at more than ten it is
  FAIL null: no limit before a whole day was heard
  FAIL the household's staleness scale stretches the limit
  FAIL a thermal power meter that does not see hot water gives no heat in a hot-water run, and its reading in every other (D17-s1-73)
  FAIL the heat curve learns from water between 0 and 75 °C, both ends in, and from nothing colder or hotter (D2-s2-78)
  FAIL a closing read that fails leaves the mean of a cycle metered for half its time or more, and none of one metered for less (D1-s2-02)
  FAIL a meter that fell silent is not metered since its last change: a cycle with no change has no mean, one with a late change that before it
  FAIL a lost valve target hands the plan back the configured one, and a returned one is read again (D1-s2-03)
  FAIL with no target configured the last one read stands for six hours, and no longer or when the entity is gone: 0 is the comfort ceiling
  FAIL a zone is read by its own sensor, the first by the house's, and any other by the mean of its rooms (D17-s1-03)
  FAIL with one of a zone's two rooms dead the plan starts from the other and no learner takes it; with both dead nothing stands for it; the first zone stays the house sensor's, and read by its rooms is the plan's alone
  FAIL the state then holds the living room's temperature, and the learners' gate is shut for that zone alone
  FAIL what the plan starts on keeps the living room's reading where the learners' baseline holds the model's; an unread zone is the model's
  FAIL the rating given for a stored source bounds the heat planned from it, and without one its own release does (D17-s1-72)
  FAIL one clamp: inside, past either end, and not a number, which is the low end wherever it is asked (D7-s3-79)
25 of 460 FEATURE CHECKS (inputs) FAILED
```

The slab's verdict put back before this cycle's mode is read:

```
  FAIL the floor return seeds the slab by this cycle's mode: in the first heating cycle after hot water, and not in the first hot-water one (D2-s1-73)
1 of 460 FEATURE CHECKS (inputs) FAILED
```

Room source B fed from A's sensors, by hand (`_SLOT_CONF["a"]` for every slot), which no check noticed before:

```
  FAIL room source A reads A's surface, power and flag and B reads B's, by kind (D7-s3-10)
1 of 460 FEATURE CHECKS (inputs) FAILED
```

Every site of the new code is pinned under `tests/mutation_ledger/killed_by/`.

## Null control

In 73 installs of `tests/generality_matrix.py` (zones, tanks, valve modes, hot water) with every sensor alive, the plan's configuration, house and inputs hash the same on main and here in 73 of 73. The published data differ in 36, in one thing: the list of reading ages no longer names a live sensor nothing in that house stands on (indoor humidity without the mould guard, the frequency number of a pump that is not driven on it, the tank's room without a tank). The same hashes move in 73 of 73 when the indoor reading is moved by 0.1 K.

A house whose sensors all live, 36 hours of change and then a steady run of 12: no sensor is called dead, as on main (the reviewer's `p_live_house.py` on `probe/pre-t-review-r13-seam-readings`).

## Figures

- The finders' harnesses, main at 4989674191b5 against here. They are on no branch of this repository's history; each is named in its issue, and all lie in commit 04c4a68619 under `reports-judge-pass1/`:
  - energy booked when the closing read fails, 0.000 to 0.750 kWh (D1-s2, h10_meter_closing_read)
  - paths holding a lost valve target, 2 to 0 (D1-s2, h6_lost_and_flicker)
  - notices for price slots not in use, 3 to 0, and for the three in use, 3 to 3 (D12-s2-twin, h71_inactive_price_slots)
  - problems named for switched-off slots, 7 to 0 (D12-s2-twin, h72_disabled_entity_reads)
  - a lost frequency number missed, 1 to 0, and a lost sensor blamed on it, 1 to 0 (D12-s2-twin, h73_freq_sensor_shadow)
  - COP samples in hot-water runs the meter does not see, 3 to 0 (D17-s1-twin, f_heat_meter_sees_dhw_thermal_power)
  - heat planned over a stove's rating, 5.869 to 0 kW (D17-s1-twin, f_room_source_rated_kw_no_stored_cap)
  - solar surplus from a 1e308 W forecast, 1e305 to 0 kW (D1-s3-twin, m6_pv_unbounded)
  - samples the heat curve takes from -10 °C water, 1 to 0 (D2-s2-twin, d2_s2_78_flow_curve_bias_lower_bound)
  - lift for a room at its target in a zoned house, 0.7 to 0 °C, and for a cold room without zones, 1.0 to 1.0 (D17-s1, h_lift)
  - readings a replay judges by the wrong clock, 342 to 0, and calls stale for it, 170 to 0 (D14-s3, replay_clock)
  - clamps that answer a number that is none with opposite ends, 1 to 0 (D7-s3-twin, m8_duplicated_shapes)
- Two of them drive functions that are gone. In their place: how far the slab moves in the first heating cycle after a hot-water run, 0.0000 K on main and 4.2000 K here; 1.2600 K on both when it heated before. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_seam_readings.py switchback`, and the same with `--repo` naming a checkout of main. For room source B, the last mutation above
- How long a dead house meter is believed: never refused on main, 24.5 h here; slots of one machine refused, 0 on both. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_seam_readings.py silence`
- The plan's inputs, main against here: 0 of 73 lines differ. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_seam_readings.py houses`
- Architecture score against the merge base: dS +0.0077, IMPROVES. `python3 tools/audit/archscore/score.py --diff origin/main`
- Structure: three rows fall, none rises. `python3 tests/structure.py`

What changes for a user: fewer false sensor problems, and a dead house meter is named after a day. The plan moves only where a reading was wrong or lost: a zone read by its rooms, a stove with a rating, a hot-water run a heat meter does not see, a valve target that is gone. The record of how long a meter stands still is in memory, so it starts again with Home Assistant, and a meter that died before that is not refused.

## Red checks

None on GitHub yet. On the machine these runs were made on, `tests/replay.py` ends red at its CPU budgets; main does too: on `synthetic-dhw-only.json` it reads 3.09 to 3.17 and 0.244 to 0.250 there, this head 3.11 to 3.15 and 0.238 to 0.248, against budgets of 2.708 and 0.184. Every other check of that script passes.

## Forward-carry

- The plan's notice and stand-in for a dead weather feed (row 4 of the prework on stale readings) belong to the one object per feed of ADR-R13-010, in `custom_components/heatpump_optimizer/coordinator.py`. Carry: R13-SEAM-FEEDS
- The first cycle does not wait for every store, the arbiter's record (`custom_components/heatpump_optimizer/arbiter_record.py`) is marked loaded before it is read, and an options save inside a factory reset is lost (rows 5, 6 and 7). Carry: R13-SEAM-LIFECYCLE
- The heating-curve controller's last MQTT message has no age (row 10, `custom_components/heatpump_optimizer/heat_curve.py`); the command is sent again with each solve. Carry: R13-SEAM-FEEDS
- A fan's off flag keeps its last word (row 11, `custom_components/heatpump_optimizer/inputs.py`). Kept so: it is pushed when it changes and rests for months, and `unavailable` says it is gone. Carry: dismissed: pushed on change
- `read_groups` in `custom_components/heatpump_optimizer/inputs.py` now answers each zone's temperature and whether a learner may take it; the branch that publishes zones gives it an age at the same place, so the two are to be joined there. Carry: R13-NZONE-PUBLISH
- A zone read by its rooms still does not learn its own heat loss ratio: `held_back`, `split_zones`, `_group_row` and `saved_splits` in `custom_components/heatpump_optimizer/zone_learning.py`, and `_thermometer` in `custom_components/heatpump_optimizer/early_cutoff.py`, ask for the zone's `sensor_entity` alone, as on main. One owner of "this zone's thermometer" would answer all five. It switches that learning on in every home with zones, and changes what a stored ratio was fitted on, so it needs a measurement of its own and is not in here. Carry: R13-NZONE-PUBLISH
- The main room sensor stands for the first zone in the list even when it hangs in another. Which zone it belongs to is the plan's anchor and not changed here; `docs/configuration.md` now says to put that zone first. Carry: R13-NZONE-PUBLISH
- A finished hot-water charge in a combined mode, without a duty report, still reads as running while the step in force plans hot water (`with_dhw_under_way` in `custom_components/heatpump_optimizer/pump_signals.py`; by reading, not run). No sensor says the charge ended, so ending it is a rule about the tank and no matter of reading a sensor. Carry: R13-HOT-WATER-STEP
- A combi store with only a buffer probe never shows an unplanned charge: `_observe_heat_energy` in `custom_components/heatpump_optimizer/coordinator.py` hands on the hot water probe alone (by reading, not run). The buffer probe sits in a store that space heating moves too, so it needs its own rule for the rise. Carry: R13-CLOSEOUT-CLEANUP
- Some 70 hand-written clamps are left in files other open branches hold; `clamp` in `custom_components/heatpump_optimizer/const.py` is theirs to use. Carry: R13-ONE-FACT-ONE-OWNER

- Two branches after this one meet it in two places. The humidity now comes from the forecast row that covers the hour, and whether the grid fee is live is worked out in `custom_components/heatpump_optimizer/inputs.py` (`record_secondary`). The weather feed's object should take over both, so each keeps one owner. Carry: R13-SEAM-FEEDS

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
