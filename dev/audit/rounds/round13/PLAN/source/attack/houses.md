# Attack: features against kinds of house

Code paths are under `custom_components/heatpump_optimizer/`. Nothing was run.

**1. No power meter, or no mode reading: house learning stops.**
Proof: ADR-008, "Only `seen` teaches". `coordinator.py` `_interval_space_power` returns the commanded power when no power entity exists. `heat_energy.py:288` uses the plan's split when no duty was observed. Both sensors are optional. `docs/how-it-works.md:1255` promises the fallback ("the power the plan commanded"); `docs/setup.md:92` asks only for an indoor sensor.
As written: these houses keep their typed heat loss for ever. The plan names only "slow counters".
Change: ADR-008 and SEAM-LEARN-EVIDENCE: "Where no sensor can see it, the plan's word stays the weakest evidence, as documented, and gives way to a measurement. A house with hot water off has a known split." Control: an indoor sensor alone still learns.

**2. On/off pump under a power limit: no heat and no hot water.**
Proof: `runs.py:126` `off_under_floor` turns a step off for both duties when the cap is under the lowest level. CAPS-AND-FLOORS feeds another automation's figure into such caps.
As written: a 2 kW limit on a 3 kW pump, or a sensor stuck at 0, stops it for as long as it stands. The survey (`features.md`, `power-limit`) named this; GROUPS.md dropped it.
Change: add "The limit expires when its source goes stale; a limit under the pump's lowest level is reported, and its effect on room and tank is decided in the design; frost hold stands above it."

**3. Zone groups with a flow set-point and a power meter: two controllers on one value.**
Proof: approved design `part-2-actuation.md`, item 11, changes `_flow_target` and `_map_inputs` in `pump_arbiter.py`, and warns that `_feedback` moves the same figure. NZONE-ACTUATION lists neither `pump_arbiter.py` nor an edge to SEAM-POWER-LOOP, which moves that loop out.
As written: the room shift can be built on the old loop, or the new loop can regulate it away.
Change: NZONE-ACTUATION after SEAM-POWER-LOOP; add `pump_arbiter.py`, `flow_anchor.py`, `flow_lift.py` to its files and to HOT-FILES.md.

**4. Zone groups: a turned room thermostat is stored but not planned for.**
Proof: TIMED-WISH makes the record; the zone-by-step floor comes from THERMOSTAT. NZONE-ACTUATION has no path to THERMOSTAT (ancestors computed from PLAN.json). `rooms.py:285` `largest_shortfall` still reads the set-point, the trap the design names.
Change: add edge NZONE-ACTUATION after THERMOSTAT.

**5. Pause in winter: it ends at once, or starts a pump someone is servicing.**
Proof: ADR-003, "Frost protection ends a pause". The existing frost hold acts below +2 °C **or with no outdoor reading** (`const.py:942`, `frost_hold.py`). `docs/configuration.md:1189`: "Turn the optimizer off to keep the pump off." The survey defines pause as mode Off, which already switches the pump back on.
Change: "Only a room at the block's own floor ends a pause, with a message. The outdoor frost hold never does." If pause is Off, say that the pump then runs by itself.

**6. Any house that sets the thermostat by automation, above all in Comfort mode.**
Proof: today the value is permanent (`coordinator.py:3313`; `docs/configuration.md:530`; README.md:728 "your comfort target"). In Comfort it is the set-point used (`_fixed_mode_action`; D17-s3-07). Home Assistant's `climate.set_temperature` carries no end time. ADR-004 gives every turn an end and says nothing of a call without one.
As written: 19 °C set for the season springs back.
Change: ADR-004: state the end used when none is given; keep a permanent route; Comfort keeps its stored target at the update.

**7. Second heat source that "makes the hot water": cold taps.**
Proof: `docs/configuration.md:1406`: the season switch means enabled, "not that the burner is firing"; unmapped means always available (`availability_reason`). D17-s1-01: today the pump heats the tank anyway.
As written: HYBRID-SOURCE makes the planner believe the option, so a boiler that is out leaves nobody heating.
Change: "The pump still holds the tank's minimum and hygiene whenever the measured tank falls below need; without a tank sensor the option does not take the duty from the pump."

**8. Driven heat curve or set-point, no power switch: "Heat returns" is untrue.**
Proof: only the power switch registers `stop=True` (`pump_arbiter.py:2326`); `heat_curve.py:185` does not. README.md:1182 says other values stay. SAFE-STOP covers relays and off orders.
As written: a lowered curve stays lowered after a crash, while S3 promises heat.
Change: limit the sentence and S3 to houses with a timed switch; the check row says "not covered" for the rest.

**9. Combi stores have no control group.**
Proof: HOT-WATER-STEP's control is "68 houses with a tank of their own", but D2-s1-72's charge function changes combi stores only.
Change: add layered, uniform and tank-in-tank, one and two zones: nobody misses more.

**10. No room sensor: cold alarm and "all well" are undefined.**
Proof: README.md:228: plans start from an assumed 21 °C, then predictions (`thermal_model.py:2009`). The texts guard stale input, not absent.
Change: MESSAGE-PATH: "no cold alarm from a predicted room". ALL-WELL: absent reads "room not measured", not a permanent fault.

## Each group

- TIMED-WISH: 5
- THERMOSTAT: 6
- HOT-WATER-WISH: no point proved
- SAFE-STOP: 8
- CAPS-AND-FLOORS: 2
- EMITTER-KNOWN: 1, indirectly
- SENSOR-PLACEMENT: 1, indirectly
- SEAM-OBJECTIVE: none; EUR change is announced
- HOT-WATER-STEP: 9
- SEAM-POWER-LOOP: 3
- NZONE-ROOM-LAW: none; shadow only
- NZONE-ACTUATION: 3, 4
- ALL-WELL: 10
- MESSAGE-PATH: 10
- WHAT-IF-PAGE: none
- HYBRID-SOURCE: 7

Not looked at: wood tanks, missing prices for tomorrow, the card's code, the mold guard's formula, and the approved room design beyond its actuation part and carries.
