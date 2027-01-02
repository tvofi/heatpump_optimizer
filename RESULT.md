INCOMPLETE
Job c-nzone-publish: second reader from the home's side. R13-NZONE-PUBLISH at 92b07e15ad, merge base 4989674191. The first reviewer's F1 to F7 are not repeated. Nothing below blocks this group: each fault is older, this change makes it visible.

Findings by weight
C1. The indoor thermometer is given to whichever zone stands first in the list, and the row now calls that measured. Proven by a probe.
  Who: anyone who adds another zone before the one the indoor thermometer hangs in, a store room for example. Neither the two sections on zone groups in docs/configuration.md nor a form text in translations/en.json says that the order matters.
  What happens: `inputs.read_groups` (1544-1559) gives the first zone without a sensor of its own the indoor reading, even when that zone lists other thermometers or has no emitter. Store room first, indoor 21.3, the store's listed thermometer 13.9: the row says store 21.3, measured. The living room, where the thermometer hangs, is modelled and follows no reading as long as the list stands so. The plan starts from the same figures.
  Should: the zone that lists the indoor thermometer takes it, else the first heated zone; a zone that lists other thermometers does not. Or the form and the docs tell the person to put that zone first.
  Where: R13-SEAM-READINGS at b2d985776f keeps the rule, ahead of a zone's own rooms (inputs.py:1621-1622 there).
  Two readings in a row, merge base: indoor 21.3: store 21.3, living 21.3; indoor 22.5: store 22.5, living 21.3. Here: indoor 21.3: store 21.3, living 21.3; indoor 22.5: store 22.5, living 21.3.
C2. After a restart with late thermometers, every zone nothing reads starts from the built-in 21.0 degC instead of the house's temperature. Proven by a probe, at the merge base too.
  Who: a house of zone groups whose indoor and room thermometers do not read yet in the first cycle. `__init__.py:316` refreshes at set-up without waiting for Home Assistant's start, and the update from v12.0.0 is such a restart. No form writes `sensor_entity` (zone_flow.py, `zone_answers.build_groups`), so in a house made on the options page it strikes every zone after the first.
  What happens: `house_level` (coordinator.py:1762-1770) falls back to the held room temperature, at a start the default 21.0 (thermal_model.py:2009). `GroupWatch.observe` (zone_learning.py:147-148) writes it into every zone, so the state no longer says "none yet". When the thermometers read, only the first zone follows; the others move by the model alone (`carried`, 248-258, by reading).
  Reading: three zones, indoor 18.6. Thermometers there from the start: (18.6, 18.6, 18.6). One cycle late: (21.0, 21.0, 21.0), then (18.6, 21.0, 21.0). One solve each: 6.6 percent less power planned over the horizon in the late house (42.48 against 45.47, summed slot power over four).
  Should: while nothing has read, leave `zone_temperatures` None; `zone_groups.zone_temperatures` (609-628) then starts every zone from the first real reading.
  Where: R13-SEAM-READINGS at b2d985776f has the same lines (zone_learning.py:143-154 there). By reading, a zone with listed rooms recovers there once they read; a zone without any thermometer keeps 21.0.
C3. For whoever merges this beside R13-SEAM-READINGS. The meaning by reading, the conflicts by a trial merge. Here `inputs.read_groups` gives (value, age in minutes); at b2d985776f it gives (value, whether a learner may take it) (inputs.py:1606-1626 there). Both are pairs, so a wrong resolution raises no error: an age taken as the learner's answer turns a reading of this very minute (0.0) into "no" and an older one into "yes" (zone_learning.py:154 there), and a yes or no taken as an age is published as `age_minutes`. One named shape with all three fields rules that out. The trial merge of 92b07e15ad and b2d985776f conflicts in coordinator.py, inputs.py, thermal_learning.py and tests/structure_budgets.json, not in zone_learning.py or rooms.py, where the two readers of the pair stand. F2 names the conflict, not that it can pass in silence.
C4. Notes.
  - F2 is answered by the R13-SEAM-READINGS branch, where a later zone reads the mean of its own rooms, not by this one (by reading). Its hardest case: in a house without an indoor thermometer no zone follows any reading; all three stayed at 21.0 with their listed thermometers at 21.2, 22.8 and 13.9 (probe).
  - `min_c` is the comfort band's floor. What else raises the floor in the solve (mold floor, confidence margins, room lift) is not in it, while payload.py calls it the floor the plan holds the group to now (by reading).
  - `age_minutes` has no reader in the card: the age is published and not shown.
  - No check drives `handle_apply_topology` with a zone place; the new check stops at the schema.

The roster's findings and carries
- D5-s4-01, the one finding, is closed at 92b07e15ad. Schema: services.py with `topology.ZONE_POSITION`; drag, arrow keys, tidy, undo and save all handle zone places, and schema, handler, options, `describe_setup` and card pass them on unchanged. The check "layout: every box a zone group draws can be moved" calls the real schema and would fail without the change. Comment: corrected by 6342555582, which settles F7 too.
- The roster lists no carry. The carries of the absorbed R12-NZONE-CYCLE-SURFACE are routed as done, obsolete or moved to other groups; none is open here.
- Plan fact `zone-names-and-traces`: the writer is there, and the exemption in the card comparison is gone.

Followed and found right
- Eight homes at 92b07e15ad, reads and payload without a solve: three zones from the options page, store room first, own sensors, one zone, 32 zones, no indoor thermometer, hot water, no zone groups (null control: no `zones` key). Steps: all thermometers late, read, indoor lost, one 12 hours old, back, economy, away. No step raised; every row is valid JSON, `measured` exactly where there is an age, floor never above target. A lost or old thermometer keeps its last value as modelled; away leaves the store's lower target alone.
- By reading: `away.held_at` uses the bands, the widening and the holiday dates the solve uses; `zone_forecast` has the offset and length of the room series on both solve paths; no store or entry version changes, so the update from v12.0.0 needs no migration; a removed zone's stored position does not refuse the next save.

Going back to v12.0.0, by reading, not run
- After a zone box was moved here, each layout save there is refused whole: its schema takes `POSITION_PLACES` alone (services.py:263 at the tag), and its editor starts from the stored positions and sends them all (card 21977 and 22429 at the tag). How its setup page hands on stored places was not read at the tag.

Left: homes with a wood tank, two stores or a steered valve, a zone renamed or removed in the middle, days of 23 and 25 hours; whether the card's twelve verdict words, each there in six languages, cover every code of room_history.py; the words for zone boxes in the text summary and on the Configure button; `group_readings` in mode off and after a reset of learning.
