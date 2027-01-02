A developer who replays a home's "Download diagnostics" file got another house than the one that sent it. The replay threw the home's learned values away or crashed on them, heard no change between two cycles, ran in UTC, and read a flat price past the recording. The download itself left out hot-water windows, quiet hours and fee rules without saying so. Several checks on this path passed because they had nothing to check.

Now one module reads a download, one loop runs what the integration starts, and a check that did nothing fails. No plan, setting or write of a running home changes: the product half is the debug collection, which is off unless a person turns it on, and one guard in the interval diagnosis.

Closes #5206
Closes #5266
Closes #5320
Closes #5335
Closes #5341
Closes #5344
Closes #5345
Closes #5376
Closes #5381
Closes #5382
Closes #5411
Closes #5413
Closes #5414
Closes #5415
Closes #5420
Closes #5421
Closes #5428
Closes #5429
Closes #5430
Closes #5470
Closes #5471
Closes #5472
Closes #5476

Part of #3758: its three tool instances (an empty section in the ingest, a generated bundle whose drift latch never ran, a replay of no cycle) are closed here. Its product seams are not in this group, so the class issue stays open.

## What changed

**The replay** (`tests/replay.py`)

- What the integration starts runs as real tasks of one loop, to its end before the next cycle. A task that fails or hangs is a failure of the replay (`spawned`). #5471, #5472
- Each recorded change between two cycles is set at its own instant and handed to the listeners. The booked energy and cost must equal the recorded meter and price to 1 %, over the spans the meter covers (`booked`). A total compared over no span at all fails by name, and the count of spans is printed. A restart or a reload leaves out the one span it cut open, no longer the whole check. Only the home's own settings excuse a total: no power meter mapped, or, for the cost, own solar. #5470
- The entry goes through the integration's own migration first, and the clock is the home's. #5345
- A home that fetches its own prices plans each quarter on the price its sensor wrote in that quarter; before, each got the one before it, as the sensor writes just after the quarter begins. Where the sensor wrote none, and past the recording's end, it plans on the price its own solves were issued. Past the end without them a step is unknown, no longer one repeated price. #5376
- A one-shot timer that falls due between two cycles fires, so a compressor run shorter than a cycle is counted.
- A row whose attributes alone changed keeps its time of change, as Home Assistant keeps it, and a published price already at the sensor's next value is not called frozen. #5411
- The checks read the home: readings in °F, money in the home's currency, and a fixed setting near the price is no frozen value. #5414, #5476, #5411

**One reader of a download** (`tools/replay/home_download.py`), used by the ingest, both replays, the cost audit and the grade harness

- It opens Home Assistant's wrapper, pairs real and masked entity ids, reads watts as watts, applies VAT, surcharge and grid fee, and says "not recorded" where it was zero, also for the cost of energy bought while the price was missing. #5382, #5415, #5381
- A meter's reading ends where the integration would call it stale, so the time Home Assistant was off is not metered. `debug_replay.py` counts the starts inside the window.
- The ingest fails on a missing or empty replay half and on a stored number replaced by text. #5429

**The download** (`replay_doc.py`, `debugger.py`, `setup_history.py`)

- Settings written in a grammar (windows, quiet hours, fee rules, peak months, COP map, building age) are read into numbers, days and months and written again from those, never passed as text. What does not read is dropped. The download states a tariff by kind and year, in the replay half, in its configuration and in an exported file; the fees and peaks the tariff set stand in settings of their own, and a replay prices from those. #5428
- The seven per-day hot-water windows were never on the list of settings to keep: the list was built from single names and they share one. Found here, closed here.
- `withheld` in the replay half names each setting, state and option list it does not carry whole. An option that holds a digit is still left out, by the exporter's rule against house numbers; now its select is named.
- Rows say when a sensor last reported. Home Assistant's recorder does not give it in the call used before. #5420
- A select's rows carry its options, and a set-point's rows its own range and step (number, number helper, climate, water heater, the compressor's frequency). The recorder stores none of them, so a set-point of 47.5 was written as 47 in a replay. They are read from the entity when the file is made, and from the registry by the exporter. #5421
- `withheld` also names each mapped input with no recorded row, each attribute the replay reads that no row states, and a price series that lost a row. `debug_replay.py` prints them, and for an older download the set-points whose range or step is missing.
- Price rows that spell their time `startsAt` are kept, and so is the mark of an entity that only repeats what it was told (`assumed_state`).
- A damaged store no longer puts NaN in the file; a cycle that publishes three times counts once, in the feed, sensor and solver tests alike; self-tests cut off by a reload run once the next start has done a cycle of its own. #5266, #5413, #5320
- An interval record without its time is skipped. #5335

**The other checks**

- `install_replay.py` exits non-zero when a registered house did not run on this tree, and names it. All twelve run now. #5341
- `release_speed.py` also counts hot-water steps, so a house with hot water only is judged, and a replay that did no counted work is refused. #5430
- `card_drift.mjs` opens the picker and the menu, and a state whose driver finds nothing fails. #5206
- The generated week moves the dates inside its price lists too. #5344

## Head

`5b5285381c6c5bea2af9cba95b8b26cd2b486cb8`

## Figures

Each finding's own count, on `origin/main` (`4989674191b5`) and here. The harnesses are the finders', from `handoff/audit-r13-find-B3`, `-B4`, `-B7` and `-B10`; they are not in this tree yet.

| finding | main | here | read with |
|---|---|---|---|
| booked cost against the meter, 12 h | -4.58 % | 0.00 % | the finder's replay_events, seat D14 s3 |
| false defaults in a °F home | 6 | 0 | the finder's no_default_units, seat D14 s3 |
| collections without self-tests after a reload | 1 | 0 | the finder's h5_self_tests, seat D1 s1 |
| card states that show nothing | 2 of 10 | 0 of 10 | the finder's drift_reach, seat D4 s3 |
| hot-water house refused by the speed tool | exit 1, 48 solves | exit 0, 48 solves, 154740 hot-water steps | the finder's release_dhw_house, seat D9 s3 |
| failed cycles in a generated 3-day bundle | 48 of 96 kept | 0 of 144 | `python3 tools/replay/dbg_bundle_gen.py --days 3` |
| registered houses not run, plain day | 5 of 12, exit 0 | 0 of 12, exit 0 | `python3 tools/replay/install_replay.py --null --day plain --interval 30` |
| writes of a 47.5 °C hot-water target in 8 replayed hours | nine, each 47 (at `08c11494b8`) | one, 47.5 | a synthetic home exported by `tools/replay/export.py`, its set-point a number with step 0.5 |
| 3-hour replay of `synthetic-dhw-only.json` without the meter's rows | passes, `booked=0` (at `08c11494b8`) | fails: `booked=2`, 0 of 5 spans, the meter named | `tools/replay/debug_replay.py --fixture` |
| the same with the rows | passes | passes, 5 of 5 spans | the same |
| drift-latch calls while a 2-day bundle is made | 0 | 96 | `python3 dev/audit/rounds/round11/D15/s2/m6_null_ring.py --days 2` |

The cost of a replayed cycle has not moved. `tests/replay.py --one tests/replay/synthetic-dhw-only.json`, three runs of each tree by turns on one box: main `cpu_ratio` 3.25 to 3.54, here 3.09 to 3.40. That box is slower than the recorded classes, so both trees read above the budget of 2.708 on it.

The grade of one synthetic download, `python3 dev/audit/harnesses/r10_scores_envelope.py --bundle`, beside the integration's own `presets.house_grade`: main 17.6, 17.6, 17.6 for three sets of building answers; here 53.8, 11.2, 5.8; the integration 53.8, 11.2, 5.8.

A synthetic download wrapped as Home Assistant writes it, with real ids outside the replay half: main stops with `'NoneType' object has no attribute 'add_done_callback'`. Here 48 cycles run and no learner starts again. Without the wrapper's configuration there are no ids to pair, and `learners_restarted` names the sensors.

The two recorder calls were run against a real Home Assistant 2026.12.4 recorder (SQLite): `get_significant_states` gives a repeated report as unreported, `state_changes_during_period` gives its time.

Random texts of each grammar, each read by the product's own parser before and after: `python3 tests/debug_collect.py` prints `structured_texts`. No text changed its meaning, and none the product refuses was kept.

## Null control

- `tests/debug_collect.py` seals every registered house on every special day, 84 in all: the thermal model and the grid fee read the same house from the replay half as from the running entry.
- `python3 tools/replay/install_replay.py --baseline 4989674191b5`, all twelve registered houses (radiators and floors, one to three zones, one tank, two tanks and combi, manual and written valves, with and without hot water): a plain day and a day with own solar at 30 minutes, and a plain day at 120 minutes. Every price, comfort figure and number of starts is `same` as with the integration on main. The first was run at `08c11494b8`, the other two at `5258ae0883`; between those two and this head this branch changes the debug collection alone.
- The seven houses that ran on main before give the same plan figures here with the new replay.
- Golden fixtures are untouched and both claim files are as on main.

## Mutation proof

Each planted by hand, with the check that refuses it. The unmutated tree passes every driver named. The last four are the code as it stood before the first review, under the checks added for them.

| planted | refused by |
|---|---|
| recorded rows are not delivered between cycles | the hot-water fixture's replay: `booked` cost 3.098 against the meter's 3.408 |
| the entry is not migrated | `install_replay.py --self-test` |
| a refused house exits 0 | `install_replay.py --self-test` |
| the stores are laid down with their real ids | `home_download` gate check, `tests/entities.py` |
| the id map is empty | `home_download` gate check, `tests/entities.py` |
| an empty replay half passes the ingest | `debug_ingest` gate check, `tests/entities.py` |
| a stored number turned to text passes | `debug_ingest` gate check, `tests/entities.py` |
| rows of one cycle are not told apart | `tests/debug_collect.py` |
| no last report in a row | `tests/debug_collect.py` |
| every recorded report walked for every row | `tests/debug_collect.py`, 576 looks a row against 20 |
| a set-point's range and step are not put back | `tests/debug_collect.py` |
| the span a restart cut open is compared | the command line's own check in `debug_replay.py`, `tests/entities.py` |
| the exporter puts no range and step back | `tests/replay.py`, `export:a_set_point_keeps_its_range_and_step` |
| a tariff is stated in another form | `tests/debug_collect.py`, and `export:a_grid_tariff_is_stated_by_kind_and_year` in `tests/replay.py` |
| a total compared over no span passes | `control:booked` in `tests/replay.py`, and the command line's own check in `debug_replay.py` |
| the cut-off self-tests start before a solve | `tests/debug_collect.py` |
| sensor and solver self-tests count rows, not cycles | `tests/debug_collect.py` |
| a quarter takes the price standing at its first instant | `control:prices` in `tests/replay.py`, run by `tests/entities.py` |

The card gate against itself: with one piece of markup changed in the picker, the gate on main reads all 50 states as identical and this one reports drift on both states.

## Unpinned sites

None. `python3 tests/mutation_table.py --scope changed --max 0` passes on an empty pool; every site this diff adds is pinned under `killed_by`.

## Architecture score

Architecture score: dS +0.0007 IMPROVES

No budget is raised: `python3 tests/structure.py`. `N-silent-zero` seams fall below the recorded count, `python3 tools/audit/classes/n_silent_zero.py`.

## What was weighed and left

- **Last reports by a direct SQL query.** Exact for every row, but it reads the recorder's private tables. The public call misses rows that changed attributes alone; those say nothing, as before.
- **The product's parsers in the exporter.** `export.py` loads `replay_doc.py` on the home's box with no sibling module, so the readers are its own, and `tests/debug_collect.py` holds each to the product's parser.
- **Masking the ids in the stores at download time.** It would not help a download already made. The reader pairs them instead.
- **The forecast past the recording.** It is the last recorded weather, not the one the home was given, and the planned cost of a short window can lie some per cent off for it. The download's issued rows hold the real one, so a later change can lay it in as the prices are now. `debug_replay.py` says so on every run.
- **The instance's unit.** A download does not say whether its home counts in °F. A climate's or water heater's target is in that unit, so in such a home it is read as °C in a replay. Main does the same.
- **Interval timers.** What runs on a fixed interval alone is still not replayed; `tests/replay.py` says so.

## Red checks

none

## Forward-carry

- The card E13-BUNDLE closes with one local run on a real download, listed in the result of this group. Carry: R13-REPLAY-HOME
- Any change to `debugger.cycle_row` has to add its field to `store_schema.py` in the same diff, or the stored row is dropped at the next start. Carry: R13-SEAM-LIFECYCLE

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
