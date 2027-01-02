Design review: approve fd5a83aced3cffbe77e175d223c19ea4b425254c


R13-SENSOR-PLACEMENT, round 2. The `-wip` twin `7d6d9912c385` is older first-round work. The fixer may start once learn-evidence is merged. Each note below is one rule or one line and changes no shape; the first four would reach a home if left out, so each needs its failing test first. Product lines are those of learn-evidence's `f2cbbdd472`, where the prototype still applies and the anchors stand once each.

## The first review's points

| point | met | by what |
|---|---|---|
| 1 rows set aside | yes | `aside.py` run again on `d850748c` and on `f2cbbdd472`: same output. Emitter rows, `lead_pending` and `drift_days` stay unproven, as the note says |
| 2 a floor's heat | yes | two-floor rig: upper sensor +15 K jumps .201, verdict day 3; good one .022, none. "Answered" cannot be seen: note `answered` |
| 3 long intervals | yes | 15, 20, 30, 31 minutes judged, 45, 60, 90 silent; 0 of 80 well placed warned at each |
| 4 a false verdict's cost | yes, as asked | the first `aside` survives a second beginning; two gaps in Ignore: notes `edited`, `moved` |
| 5 area 140 | yes | both setups store 140 untyped; the rule is buildable. Not run |
| 6 kind unknown | in part | 0.21 holds, but a stored "floor" is the setup's default too: note `answered` |
| 7 setup matrix | yes | there, with its rows marked not run; zone groups: note `groups` |

## My houses (40 a kind, 21 days, 30-minute interval as Home Assistant runs it; warned at 0.14 / 0.21)

| thermometer | warned | thermometer | warned |
|---|---|---|---|
| well placed: any weight / light / light and leaky | 0/0, 0/0, 0/0 | fans: evenly / room gets 1.3 / light 1.3 / 1.6 | 0/0, 0/0, 2/0, 16/0 |
| by a window: any / light / sun on it | 0/0, 0/0, 0/0 | floor's heat per m² entered .6-.9 of the true: any / light | 5/0, 2/0 |
| over the radiator under a window, +.02 / +.08 | 0/0, 35/12 | the same, .5-.7: any / light | 13/0, 21/0 |
| near a stove: +5 K / with the heat / +10 K daily | 0/0, 0/0, 0/0 | zone group gets 1.5 / 2 / 2.5 / 3 times its share | 1/0, 24/0, 35/7, 36/17 |
| room without heating: closed / open door / stove in it | 0/0, 0/0, 0/0 | bad by .06 / .1 / .15 K per W/m² | 37/0, 38/35, 38/32 |

A well placed one was never told it stands wrongly. A window, a stove or an unheated room is not found either: the check sees only heat from the heating, so "no swing found" must not read as "hangs right" (the note says so).

## Notes for the fixer

- `edited`: `aside` keeps no anchor. Entered loss raised 1.35 times to the truth while the verdict stands, then Ignore: .273 kW/K, truth .2025. Keep `house_heat_loss_anchor` and the sensor ids beside the rows; Ignore re-anchors by them (then .2025) and drops a row whose other sensor was replaced (outdoor sensor: gains came back). Carry: R13-SENSOR-PLACEMENT (item edited)
- `moved`: bad sensor (1.785) moved, 21 good days teach .992 on 1008 samples; a later false warning and Ignore bring 1.785 back, still 1.12 three weeks on. A later beginning replaces `aside` where the loss has since been learned on at least as many samples as `aside` holds; else it stays. The notice should say: after moving it, do not choose Ignore. Carry: R13-SENSOR-PLACEMENT (item moved)
- `answered`: both setups store radiators above, floor below and the area part 0.5 unasked (`quick_setup.py:301`, `:313`, `config_flow.py:1151`), as with 140. So 0.14 only where `zone_emitters` lists the zone's kinds, and on a two-floor house only where the area part is not the stored 0.5; else 0.21, judged, not silent: 0 of 160 above. Cost: the rig's upper sensor at +10 and +15 K (.142, .201) is then missed until the kinds are listed. Carry: R13-SENSOR-PLACEMENT (item answered)
- `groups`: with the other groups' valves shut a group gets more than its share. A look only where `GroupWatch.over` says every group called through the interval, or no group's calling is known; test both. Carry: R13-SENSOR-PLACEMENT (item groups)
- `two-sensors`: `curve_learner` and the emitter rows belong to the indoor and the lower sensor; Ignore on one must not put them back while the other's verdict stands. By reading. Carry: R13-SENSOR-PLACEMENT (item two-sensors)
- `stub`: `tests/hastub`'s issue registry has no `dismissed_version`; the Ignore tests need it first. Carry: R13-SENSOR-PLACEMENT (item stub)

## Decided in the owner's place
An answer the setup filled in counts as not given (`answered`): it follows "strict rather than eager" and misses more. Nothing is open.
Not run: full suites, zone groups in the product, weekly copies with `aside` (not built). Sibling designs not read again; the first review found no second judge in them.
