**Release notes, first line: import the blueprints again, and set your charger's power on the EV one, or a car on a 16 A or 20 A fuse may not be charged.**

Each blueprint now reads what the integration publishes instead of guessing (R13-BLUEPRINTS, ADR-R13-011).

- `price_model.DayPrices` ranks the current price among today's published all-in prices; the current-price sensor publishes it as `day_rank`. The day's cheapest price reads 0.
- `manual_override` publishes `created_at`, the override's identity.
- Price-peak blueprint: follows `day_rank` (enter 75 %, return 65 %), fixed prices optional and capped at 50000; acts on every reading and at Home Assistant's start.
- EV blueprint: asks for the charger's power (default 11 kW, so an automation made from the old file still loads), stops on what is true at each reading, starts only with a house meter. Its description now says one charger per headroom sensor: two chargers on one sensor start together and can take more than the room.
- Manual-plan blueprint: once per override across reloads and restarts, names the pinned channels, prints a local clock time. Switching the optimizer off and on announces it again (unchanged, now said by the blueprint's description and by the manual-plan example in docs/automations.md).
- Notifications blueprint: holds the monthly receipt until quiet hours end. A restart or reload during the wait drops it; the description says so.
- Economy at Home Assistant's start sets the mode for the price at that moment, over one set by hand (said in the description).
- Three descriptions say a second entry's ids end in `_2`.

The night carry on the roster (charger power not set counts as 11 kW) is answered by the release line at the top. Two reviewer notes are dismissed: a price list starting after local midnight (no source seen doing it), and a charger switch reading `unknown` (as with the old file).

Closes #5173
Closes #5177
Closes #5178
Closes #5225
Closes #5227
Closes #5228
Closes #5229
Closes #5250
Closes #5673

## Head

ca34e95a6c09bc54f4516a6024721729587d6b71 (merge of main 8cc5845e0bf2; merges cleanly with main 307d9a2dff98). Since 7da4cef51c13: main taken twice and one text-only commit; `tests/features_actuation.py` conflicted (both sides appended a block at the end; both kept). At this head, run whole with exit code 0: `tests/entities.py` (3530 passed), `tests/doc_claims.py` (493), `tests/structure.py` (ratchet passed), `tests/features_actuation.py` (795), `tests/features_plan.py` (725). The other figures below are the earlier head's.

## Mutation proof

- The previous blueprints against the new checks: eight checks of the section fail at the first handoff's head a735df0b05 (`git checkout origin/main -- blueprints/`, then run the section).
- `spot + fee_now` for each step's fee in `DayPrices.price_now`: "the day rank adds each step's own fee" fails.
- `held[2] != fee_now` (date left out of the held day): "the day rank is read again over midnight on the same price list" fails.

## Null control

Base harness values: EV 11 of 36 cells cycling, receipt blueprint drops the event in quiet hours, 4 messages for one manual plan over 3 reloads. `env_drift.py --all` moves only the two new leaves (`price_day_rank`, the sensor's `day_rank`) in six coordinator fixtures, over 57 scenarios; no number moves, so no kind of house, zones, tank, valve mode or hot water plans differently. Those fixtures' new leaves were added by hand from a `golden.py --record` run, float values elsewhere untouched; they are claimed.

## Figures

- Companion (sha1 c4a057c89b9e4dacb8747aca7defb1549cf328d3, the finders' cells applied to either tree; `PYTHONPATH=tests/hastub python3 companion.py` from a tree root, companion/companion.py on refs/heads/probe/pre-t-fix-r13-blueprints; D4S2_SEAT names the extracted finder folder), base -> head: EV cells cycling 11/36 -> 0/25 started; price days switching both ways SEK 2/7 -> 7/7, EUR 1/7 -> 7/7; economy hours on the seven project days 24,24,24,24,24,19,17 -> 7,7,7,7,5,7,3; currencies whose 1 SEK threshold cannot be entered 13/20 -> 0/20; false heating claim 1/1 -> 0/1; raw UTC stamp 1/1 -> 0/1; messages for one plan over 3 reloads 4 -> 1; same-expiry replacement notified 0 -> 1; unqualified entity-id claims 3 -> 0.
- The finders' `ev_cycle.py`, `peak_defaults.py` read `trigger[].above`, which the new files do not have: they run at the base only (11/36, 2/7), hence the companion.
- Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff <merge-base>`).
- Mutation table: `python3 tests/mutation_table.py --scope changed --base <merge-base> --max 0` reads 0 unpinned; two comparison bounds are triaged equivalent.
- Economy on a day with 16 dear hours never reaches 75 %, so stays in the normal mode. A price list that starts after local midnight gives no `day_rank` that day.
- `tests/structure.py --record`: `module_excess_loc` down.
- The D17 F5/F6 harness (`h_findings.py`) was not read at either end; the checks above cover its two findings.

## Red checks

none seen here; the body lint's red history was not read in this box.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
