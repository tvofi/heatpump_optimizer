INCOMPLETE
# x6-stores: stored data and the settings entry, every r13 branch and design

Read 2 January 2027, 01:00Z to 01:48Z, against v12.0.0 and main 33fe6194ce. "Run" is what a small run of the branches' own code showed; the rest is read, not run.

## Findings, by weight

1. **The way back from a trial version warns about the wrong thing.** README "Trial versions" and the way-back text in `stamp.py` (R13-BETA-CHANNEL) say that what was learned may start again. No branch raises a store's version, and v12.0.0 only leaves a new key unread, so the learners survive. What does change meaning is not named:
   a. Comfort weight (R13-COMFORT-MONEY). 7.5 moves the typed weight towards the default of 5 where the currency is not on the krona's level. v12.0.0 reads that figure on the krona's scale. A figure typed there and updated again gets no mark, because the entry already says 7.5: it is never restated.
   b. Holds (R13-SEAM-HOLD-LEDGER). The file keeps version 1 but its rows change. Run: a file saved by the branch at 52a3883b39 and given back with Off by v12.0.0. The mode's row is refused (it wants a number). Set-point and night hour have no writer: a log line names the value to set by hand. The curve's offset is written. The arbiter's file no longer carries `night_before`, and its `written` names the slots, so v12.0.0 takes no reading either: the night registers keep the optimizer's hours after every later Off. Read: a pump left in hot water only stays there if Off comes before v12.0.0's first own write.
   c. Away goes off (R13-TIMED-WISH says so itself); a room's or a hot-water wish is dropped.
   Smallest change, in R13-BETA-CHANNEL's two texts: first step "set the mode to Off and wait one cycle", so that the newer version gives everything back itself; then "note your comfort weight, and type the old one again". The groups of c add their own line.
2. **The undo of a factory reset runs no migration step.** `undone_settings` only places the recorded settings, and the undo point does not say which version they are from. Run at 6b675afc88: a home with weight 20 that reset on 7.4, updated and pressed undo gets 20 back without `comfort_weight_old_scale`, so it stays on the krona's scale for good; the same home updated without a reset is marked. Smallest change, in R13-COMFORT-MONEY: the steps of `async_migrate_entry` become one function that the undo calls too, and the undo point records the entry's minor version (absent: 4).
3. **Rooms and valves are designed on a door the ledger removes, and in two shapes.** The rooms design, part 2, items 6 and 7, gives back with `register_release("room_thermostats")` and `keeps`, both gone, and keeps value found and command in a map of its own beside the ledger. R13-NZONE-BARE-VALVES wants one ledger entry a valve. The ledger looks up rows and writers by exact key, so a key per thermostat or valve has no row (no give-back at a stop, a stale plan or cooling) and no writer. Run at 52a3883b39: such a key is refused before its first write. Smallest change: the ledger takes a family of keys (`room_thermostat` and the group's id), built with its first user R13-NZONE-ACTUATION; found value and command stand only in the row, the evidence of ten days in the file's `state`. The valves use the same rule with the exit `stop`.
4. **One record, two spellings.** In the `_boost` file R13-TIMED-WISH joins kind and target (`away_house: {until}`), R13-THERMOSTAT nests them (`room: {house or zone: {until, value}}`), and R13-HOT-WATER-WISH names no key. Smallest change: R13-TIMED-WISH states the one rule before it is built and the others follow it. A room group may itself be called `house`, so a group is stored as `zone_place` names it.
5. **A group's night under its minimum** is accepted and stored by the branch one-engine-end. v12.0.0 refuses the whole list when one group does not fit and plans without room groups until the figure is changed. One line in the way-back text. Run: lowest 20, night 18 is accepted by the branch and refused by v12.0.0; night 20.5 is accepted by both.

## Names and shapes all share

| fact | key and shape | owner | v12.0.0 meets it |
|---|---|---|---|
| entry version 7.5 | option `comfort_weight_old_scale`: true, no field | R13-COMFORT-MONEY | loads, see 1a |
| whose Tibber token | entry data `tibber_account`, text, in `DATA_ONLY` | R13-SEAM-FEEDS | unread |
| loop of the return sensor | option `floor_return_loop`: upper or lower | R13-EMITTER-KNOWN | unread |
| learners' document | `comfort/per_currency`, `drift_days`, `measured_cop/echo`, `room_trust`, `moisture_mean` | one group each | unread, gone at its next save |
| monthly peaks | `peaks/closed_days` | R13-HONEST-SAVING | the same |
| day record | new file, version 1 | R13-DAY-RECORD | file stays, unread |
| holds | `armed` rows `{entity_id, value, fixed, written, owed_since}`, `left`, `state` | R13-SEAM-HOLD-LEDGER | see 1b; `left` is lost |
| wishes | `_boost` file | R13-TIMED-WISH | boost and block kept, the rest dropped |
| messages | `told`, `read`, `cold` beside `sent` | R13-MESSAGE-PATH | `sent` kept |

## What each later builder must know

- Minor version 5 is spent once a trial version carries it. The next change of the entry takes 6 and never adds to the step for 5. No branch moves a store's version today.
- The rooms design gives the room history a minor version for its new mark. It needs none: a row without the mark already reads as unmarked.
- Nothing new goes into `zone_groups` or its slot: v12.0.0 refuses the whole list for one unknown key (R13-NZONE-BARE-VALVES has this right).
- The ledger saves `armed`, `left` and `state` and nothing else. What R13-SAFE-STOP learns of a switch must outlive the hold, so it belongs in `state`, not in the row.
- The last written value stands in two files: the arbiter's, read by its pass, and the hold's, read by the give-back. After a crash between the two saves the hold says unknown and writes once more. New readers ask the ledger.

## Read and right

The three migrations (holds; entry with comfort record; away into the wish file) touch different files and can land in any order. A crash between two saves: the ledger migrates again from the old form; away stands in both files and is moved again; comfort loses the learned part and keeps the typed weight. A newer minor of the entry loads on v12.0.0. `tibber_account` stays in data through reset, undo and migration, and its write causes no reload. The replay migrates a home's entry before it plays it.

Left: the learners' branches line by line; the hotfix on `async_save` with seam-lifecycle; the comfort weight's two changes joined with R13-SETTINGS-TABLE; 4 by a run.
