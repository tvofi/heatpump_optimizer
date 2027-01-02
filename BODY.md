The card's Away return field showed the return time in UTC and, once edited, saved that hour as the home's own. Home Assistant publishes a datetime entity in UTC (`2027-01-05T17:00:00+00:00`); the card cut the offset off. With 18:00 set, the field read 17:00 in Stockholm; changing only the date then sent `set_away return_time=...T17:00`, which the integration reads as the home's clock, an hour early in Stockholm and five hours late in New York.

The field now reads the instant on the clock of `hass.config.time_zone`, by the card's existing `isoToDatetimeLocal`, which takes the zone as a new optional argument (the wood-fire fields pass none and are unchanged). Writing needs no change: the field holds an offset-less home time, and `set_away` reads it as one.

The integration's own `set_away` action is right: `away.parse_return_time` reads a time without offset in Home Assistant's zone and honours an offset when there is one. Driven through `async_set_away` in Europe/Stockholm and America/New_York, winter, summer and both clock-change nights. Two limits of an offset-less time, unchanged here: a time the spring jump skips is taken with the offset before the jump, and the repeated autumn hour is taken as its first pass.

Alternative not taken: converting by the browser's zone (the helper as it was) is wrong whenever the browser and the home differ.

Combinations (`D12.md`): home zone (Stockholm, New York, Kolkata, UTC) by browser zone (the same four) by instant (winter, summer, midnight, both sides of each clock change) in `tests/card.mjs`; an unknown, unavailable or absent return entity leaves the field empty; without `time_zone` the browser's zone is used.

Closes #5803

Base: `fix/r13-repairs-v12-0-1` (#5800).

## Head

`a54fecf47e15416b3d46221a2eecbc4867ed33b5`

## Mutation proof

By hand: the fix's revert (the card of the base under the new checks) turns both new checks red in `node tests/card.mjs`, and no other:

```
FAIL  the away return field shows the home's own clock, whatever the browser's zone, on both clock-change nights
      UTC|Europe/Stockholm 2027-01-05T17:00:00+00:00 -> 2027-01-05T17:00; ...
FAIL  moving only the date of the away return sends the home's same hour
      UTC|Europe/Stockholm 2027-01-05T17:00:00+00:00 -> set_away,2027-01-06T17:00; ...
2 CARD CHECK(S) FAILED
```

## Null control

The card's rendered tree with a return time set, base against head: with the home in UTC it is identical in all 50 drift states; with the home in Europe/Stockholm 49 are identical and only `away_return` differs, in that field's value (18:00 to 19:00). Run with a temporary copy of `tests/card_drift.mjs` whose `away_return` state carries `2027-01-05T18:00:00+00:00` and a `time_zone`.

## Figures

- `node tests/card.mjs`: all card checks pass at the head.
- `node tests/card_drift.mjs c30f79a4c502`: identical in all states, no claim.
- `python3 tests/structure.py`: ratchet passed.
- `node tests/card_browser.mjs`: on the machine used, one check fails at the base and at the head alike (`every rendered SVG shape and text lies within viewBox`, a Norwegian process-view label); every other check passes at both. CI's browser job decides.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
