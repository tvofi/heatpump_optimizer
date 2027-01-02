INCOMPLETE
Job c-nzone-publish: second reader from the home's side. R13-NZONE-PUBLISH at a74a6be3df, merge base 4989674191. The first reviewer's F1 to F7 are not repeated.
The branch has moved to 92b07e15ad since; what changed there is unread.

Findings by weight
C1. After a restart with late thermometers, every zone nothing reads starts from the built-in 21.0 degC instead of the house's temperature. Proven by a probe (the cycle's reads and the payload, no solve). Not blocking for this group: the fault is older, this change makes it visible.
  Who: a house of zone groups whose indoor and room thermometers do not read yet in the first cycle. `__init__.py:316` refreshes at set-up without waiting for Home Assistant's start, and the update from v12.0.0 is such a restart. It strikes each zone after the first without a thermometer of its own. No form writes `sensor_entity` (zone_flow.py, `zone_answers.build_groups`), so in a house made on the options page that is every zone after the first.
  What happens: `house_level` (coordinator.py:1762-1770) falls back to the held room temperature, at a start the default 21.0 (thermal_model.py:2009). `GroupWatch.observe` (zone_learning.py:147-148) writes it into every zone, so the state no longer says "none yet". When the thermometers read, only the first zone follows. The others move by the model alone from 21.0 (`carried`, zone_learning.py:248-258, by reading).
  Reading: three zones, indoor 18.6. Thermometers there from the start: (18.6, 18.6, 18.6). One cycle late: (21.0, 21.0, 21.0), then (18.6, 21.0, 21.0), and the same a cycle later. The rows then say 21.0, not measured, for an unheated store whose listed thermometer reads 13.9 and for a bath that reads 22.8.
  Should: while nothing has read, leave `zone_temperatures` None; `zone_groups.zone_temperatures` (609-628) then starts every zone from the first real reading.
  Where to fix: R13-SEAM-READINGS changes this function. At b2d985776f it has the same lines (zone_learning.py:143-154 there). By reading, a zone with listed rooms recovers there once they read; a zone without any thermometer still keeps 21.0.
  Merge base: zone_learning.py is unchanged from there; the same probe there prints: thermometers read (18.6, 21.0, 21.0).
C2. For whoever merges this beside R13-SEAM-READINGS. By reading, not run. Here `inputs.read_groups` gives (value, age in minutes); at b2d985776f it gives (value, whether a learner may take it) (inputs.py:1606-1626 there). Both are pairs, so a wrong resolution raises no error: an age taken as the learner's answer turns a reading of this very minute (0.0) into "no" and an older one into "yes" (zone_learning.py:154 there), and a yes or no taken as an age is published as `age_minutes`. One named shape with all three fields would rule that out. F2 names the conflict, not that it can pass in silence.
C3. Notes, by reading.
  - F2 is answered by the R13-SEAM-READINGS branch, where a zone reads the mean of its own rooms, not by this one. If this one is released first, a house made on the options page shows "modelled" beside a working room thermometer.
  - `min_c` is the comfort band's floor. What else raises the floor in the solve (mold floor, confidence margins, room lift) is not in it, while payload.py calls it the floor the plan holds the group to now.
  - `age_minutes` has no reader in the card: the age is published and not shown.
  - No check drives `handle_apply_topology` with a zone place; the new check stops at the schema.

The roster's findings and carries
- D5-s4-01, the one finding. Schema half: closed by services.py:262 with `topology.ZONE_POSITION`. Drag, arrow keys, tidy, undo and save all handle zone places, and schema, handler, options, `describe_setup` and card pass them on unchanged. The check "layout: every box a zone group draws can be moved" calls the real schema and would fail without the change. Comment half: open (F7).
- The roster lists no carry. The carries of the absorbed R12-NZONE-CYCLE-SURFACE are routed as done, obsolete or moved to other groups; none is open here.
- Plan fact `zone-names-and-traces`: the writer is there, and the exemption in the card comparison is gone.

Followed and found right, by reading
- `away.held_at` uses the bands, the widening and the holiday dates the solve uses.
- `zone_forecast` has the offset and the length of the room series on both solve paths; no reader of the horizon walks over all columns.
- The payload is not stored and no store or entry version changes, so the update from v12.0.0 needs no migration.
- The position of a removed zone stays in the options and goes out with the next save; the schema admits it by its form, so that save is not refused.
- docs/configuration.md on `positions` names no places and stays true.

C1 with a solve in the first cycle that reads, as the probe printed it, not interpreted (plan kWh: planned space power summed over the horizon and divided by four, None where the probe found none; then each zone air at slots 0, 24, 48, 95)
    ON TIME
       thermometers read (18.6, 18.6, 18.6)
       one cycle more (18.6, 18.61, 18.6)
       plan kWh 45.47 {'living': [18.6, 23.47, 23.34, 22.84], 'bath': [18.6, 20.55, 21.04, 21.61], 'store': [18.6, 19.32, 20.09, 20.46]}
    LATE
       first cycle, nothing reads (21.0, 21.0, 21.0)
       thermometers read (18.6, 20.99, 21.0)
       one cycle more (18.6, 20.98, 20.99)
       plan kWh 42.48 {'living': [18.6, 23.43, 23.32, 22.77], 'bath': [20.99, 20.86, 21.25, 21.74], 'store': [21.0, 20.4, 20.54, 20.55]}

Suspected, not settled
- Back to an older version after a zone box was moved: the stored `zone_*` place goes out with every layout save there, and a schema with `POSITION_PLACES` alone, as at the merge base, would refuse each save whole. The tag v12.0.0 was not checked.

Left: seven of the eight homes (only one three-zone house was walked, through the late restart), a person's own change, days of 23 and 25 hours; the verdict codes' words in six languages; the words for zone boxes in the text summary and on the Configure button; `group_readings` in mode off and after a reset of learning; the merge with R13-SEAM-READINGS was not tried.
