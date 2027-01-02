INCOMPLETE
# x6-stores: stored data and the settings entry, every r13 branch and design

Read 2 January 2027, 01:00Z to 01:30Z, against v12.0.0 and main 33fe6194ce. Everything below is from reading code; nothing has been run yet.

## Findings, by weight

1. **The way back from a trial version warns about the wrong thing.** README "Trial versions" and the way-back text in `stamp.py` (R13-BETA-CHANNEL) say that what was learned may start again. No branch raises a store's version, and v12.0.0 only leaves a new key unread, so the learners survive. What does change meaning is not named:
   a. Comfort weight (R13-COMFORT-MONEY). 7.5 rewrites the typed weight where the currency is not on the krona's level. v12.0.0 reads that figure on the krona's scale. A figure typed there and updated again gets no mark, because the entry already says 7.5: it is never restated.
   b. Holds (R13-SEAM-HOLD-LEDGER). The file keeps version 1 but its rows change. v12.0.0 drops the mode's row (`_armed_of` wants a number) and has no writer for the set-point, silent and night rows: a log line, no write. The arbiter's record no longer carries `night_before`, and its `written` names the slots, so `keep_own` takes no reading: after Off the night registers keep the optimizer's hours.
   c. Away goes off (R13-TIMED-WISH says so itself); a room's or a hot-water wish is dropped.
   Smallest change, in R13-BETA-CHANNEL's two texts: first step "set the mode to Off and wait one cycle", which makes the newer version give everything back itself; then "note your comfort weight, type the old one again". Each group of c adds its own line.
2. **The undo of a factory reset runs no migration step.** An undo point made before the update holds the settings of its day; `undone_settings` only places them. At 7.5 the old weight comes back without `comfort_weight_old_scale`, so it stays on the krona's scale for good. Who: a home that reset, updated, then pressed undo, in a currency off the krona's level. Smallest change, in R13-COMFORT-MONEY: the steps of `async_migrate_entry` become one function that the undo calls too, and the undo point records the entry's minor version (absent: 4).
3. **Rooms and valves are designed on a door the ledger removes.** The rooms design (round 5) stores "through `off_restore`" with `register_release`; that is gone, and `HOLDS` and the writers are looked up by exact key. A hold per thermostat or valve has no row (so no give-back at a stop, a stale plan or cooling) and no writer. Smallest change: one rule for a key with a part per entity, in the ledger or in R13-NZONE-ACTUATION as its first user; R13-NZONE-BARE-VALVES needs the exit `stop` on the same rule.
4. **One document, three shapes for a wish.** `_boost` gets `away_house: {until}` (R13-TIMED-WISH), `room: {house or zone: {until, value}}` and `presses` (R13-THERMOSTAT), and hot water by a time, whose key its design does not name. Smallest change, in R13-TIMED-WISH before it is built: new kinds are stored as kind, then target, then `{until, value}`; a zone's id may hold an underscore, so a joined key cannot be read back.
5. **A zone's night under its minimum** is accepted and stored by R13-ONE-ENGINE-END. v12.0.0 refuses a group list whole when one group does not fit, so going back loses every room group until that figure is changed. A line in the way-back text.

## Names and shapes all share

| fact | key and shape | owner | v12.0.0 meets it |
|---|---|---|---|
| entry version 7.5 | option `comfort_weight_old_scale`: true, no field | R13-COMFORT-MONEY | loads, see 1a |
| whose Tibber token | entry data `tibber_account`, text, in `DATA_ONLY` | R13-SEAM-FEEDS | unread |
| loop of the return sensor | option `floor_return_loop`: upper or lower | R13-EMITTER-KNOWN | unread |
| learners' document | `comfort/per_currency`, `drift_days`, `measured_cop/echo`, `room_trust`, `moisture_mean` | one group each | unread, gone at its next save |
| monthly peaks | `peaks/closed_days` | R13-HONEST-SAVING | the same |
| day record | new file, version 1 | R13-DAY-RECORD | file stays, unread |
| holds | `armed` rows `{entity_id, value, fixed, written, owed_since}`, `left` | R13-SEAM-HOLD-LEDGER | see 1b; `left` is lost |
| wishes | `_boost` document | R13-TIMED-WISH | boost and block kept, the rest dropped |
| messages | `told`, `read`, `cold` beside `sent` | R13-MESSAGE-PATH | `sent` kept |

## What each later builder must know

- Minor version 5 is spent once a trial version carries it. The next change of the entry takes 6 and never adds to the step for 5. No other branch moves the entry or a store's version today.
- Nothing new goes into `zone_groups` or its slot: v12.0.0 refuses the whole list for one unknown key (R13-NZONE-BARE-VALVES has this right).
- The replay runs the entry's migration before it plays a home, so a step placed there is replayed too.

## Read and right

An entry of a newer minor loads on v12.0.0. A newer major is kept and never saved over. `tibber_account` is in the keys a reset, an undo and a migration keep in data, and its write causes no reload. The ledger's migration reads the old form once, and a crash before its save repeats it.

Left: a run of 1b and 2; what v12.0.0 falls back to in 5; the learners' branches line by line; the hotfix on `async_save` with seam-lifecycle; the pause prototype.
